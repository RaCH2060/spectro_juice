"""Web interface for spectro2.py. Both files must be in the same folder.

Run on the Pi:  python3 app.py
"""
import atexit
import csv
import io
import json
import re
import threading
import time
import zipfile
from datetime import datetime
from pathlib import Path

from flask import Flask, abort, redirect, render_template_string, request, send_file

from classification_prediction import classify
from regression_prediction import predict_concentration
from spectro2 import LED_ON_VALUE, Led, capture, make_camera

JUICES = ["apple", "blackcurrant", "cranberry", "orange", "pineapple"]

EXPOSURE_US = 20000
GAIN = 1.0
WARMUP_S = 60
MAX_SAMPLES = 30
RUNS = Path(__file__).resolve().parent / "runs"

app = Flask(__name__)
lock = threading.Lock()  # one hardware action at a time
led = camera = led_on_since = None


def set_led(on):
    global led, led_on_since
    led = led or Led()
    if on and led_on_since is None:
        led.on()
        led_on_since = time.time()
    elif not on:
        led.off()
        led_on_since = None


def shoot(folder, log, kind, filename, label=""):
    global camera
    camera = camera or make_camera(EXPOSURE_US, GAIN)
    stats = capture(camera, str(folder / filename))
    log["frames"].append({"kind": kind, "file": filename, "label": label,
                          "time": datetime.now().isoformat(timespec="seconds"), **stats})
    save(folder, log)


def save(folder, log):
    (folder / "log.json").write_text(json.dumps(log, indent=2))


def load(run):
    folder = RUNS / run
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run) or not (folder / "log.json").is_file():
        abort(404)
    return folder, json.loads((folder / "log.json").read_text())


PAGE = """<!doctype html>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Spectrophotometer</title>
<style>
 body{font-family:system-ui,sans-serif;max-width:32rem;margin:2rem auto;padding:0 1rem}
 input,button,.btn{font-size:1.1rem;padding:.7rem;margin:.4rem 0;width:100%;box-sizing:border-box}
 button,.btn{display:block;text-align:center;background:#7a1735;color:#fff;border:0;border-radius:6px;text-decoration:none}
 button:disabled{opacity:.5}
</style>
<h1>Spectrophotometer</h1>
{% if step == "start" %}
 <a class="btn" href="/?mode=type">Determine juice type</a>
 <a class="btn" href="/?mode=fraction">Determine juice fraction</a>
 <form method="post" action="/disconnect"><button>Disconnect spectrophotometer</button></form>
{% elif step == "juice" %}
 <p>Which type of juice?</p>
 {% for j in juices %}<a class="btn" href="/?mode=fraction&juice={{ j }}">{{ j|capitalize }}</a>{% endfor %}
{% elif step == "name" %}
 <form method="post" action="/start">
  <input type="hidden" name="mode" value="{{ mode }}">
  <input type="hidden" name="juice" value="{{ juice }}">
  <label>Name the run<input name="run" value="run" required></label>
  <button>Start run</button>
 </form>
{% elif step == "disconnected" %}
 <p>LED off and camera released. To shut down the Pi, run sudo shutdown now.</p>
 <a class="btn" href="/">Reconnect</a>
{% elif step == "dark" %}
 <p>Dark image: cover the light path as it will be during the measurements. The LED is off.</p>
 <form method="post" action="/run/{{ run }}/dark"><button>Measure dark</button></form>
{% elif step == "reference" %}
 <p>Put the blank into the cuvette holder. The LED warms up for {{ warmup }} s first, so this can take a moment.</p>
 <form method="post" action="/run/{{ run }}/reference"><button>Measure reference</button></form>
{% elif step == "samples" %}
 <p>Put sample {{ count + 1 }} of {{ max }} into the cuvette holder.</p>
 <form method="post" action="/run/{{ run }}/sample">
  <label>Sample name (optional)<input name="label"></label>
  <button>Record sample</button>
 </form>
{% elif step == "recorded" %}
 <p>Sample {{ count }} recorded.</p>
 {% if count < max %}<a class="btn" href="/run/{{ run }}">Add sample</a>{% endif %}
 <form method="post" action="/run/{{ run }}/end">
  <label><input type="checkbox" name="end_ref" style="width:auto"> Measure the blank again first (put it in now)</label>
  <button>End run</button>
 </form>
{% else %}
 <p>Run finished.</p>
 {% if results %}<h2>Results</h2>
 <ul>{% for r in results %}<li><b>{{ r.sample }}</b>: {{ r.result }}</li>{% endfor %}</ul>{% endif %}
 <a class="btn" href="/run/{{ run }}/download">Download results</a>
 <a class="btn" href="/">New analysis</a>
{% endif %}
{% if frames %}
 <h2>Measurements</h2>
 <ul>{% for f in frames %}<li>{{ f.file }}: peak {{ f.jpeg_peak }}/255, saturated {{ f.jpeg_saturated_pct }}%</li>{% endfor %}</ul>
{% endif %}
<script>
 document.querySelectorAll("form").forEach(f => f.onsubmit = () => {
  document.querySelectorAll("button").forEach(b => b.disabled = true);
  f.querySelector("button").textContent = "Working, please wait";
 });
</script>
"""


@app.get("/")
def home():
    mode, juice = request.args.get("mode"), request.args.get("juice", "")
    step = ("juice" if mode == "fraction" and juice not in JUICES
            else "name" if mode in ("type", "fraction") else "start")
    return render_template_string(PAGE, step=step, mode=mode, juice=juice, juices=JUICES)


@app.post("/disconnect")
def disconnect():
    global camera, led
    with lock:
        if led:
            set_led(False)
            led.s.close()
            led = None
        if camera:
            camera.stop()
            camera.close()
            camera = None
    return render_template_string(PAGE, step="disconnected")


def analyse(folder, log):
    """Run the chosen model on every sample and write results.csv."""
    mode, juice = log["analysis"]["mode"], log["analysis"]["juice"]
    results = []
    for frame in log["frames"]:
        if frame["kind"] != "sample":
            continue
        path = folder / (frame["file"] + ".dng")
        try:
            if mode == "fraction":
                out = predict_concentration(path, juice)
                value = out["predicted_juice_fraction"]
                text = f"{juice} fraction {value:.2f}"
                low, high = out["model_range"]
                if value <= low + 0.001 or value >= high - 0.001:
                    text += f" (at the limit of the model range {low}-{high}, treat with caution)"
            else:
                out = classify(path)
                odds = ", ".join(f"{k} {v:.0%}" for k, v in out["class_probabilities"].items())
                text = (f"{out['predicted_juice']} ({out['confidence']:.0%})"
                        if out["predicted_juice"] else
                        f"uncertain: {odds}" if odds else "no prediction")
        except Exception as error:  # one bad sample must not stop the others
            text = f"failed: {error}"
        results.append({"sample": frame["file"], "result": text})
    log["results"] = results
    with open(folder / "results.csv", "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["sample", "result"])
        writer.writeheader()
        writer.writerows(results)




@app.post("/start")
def start():
    name = re.sub(r"[^A-Za-z0-9_-]+", "_", request.form["run"].strip()) or "run"
    run = f"{name}_{datetime.now():%Y%m%d_%H%M%S}"
    folder = RUNS / run
    folder.mkdir(parents=True, exist_ok=True)
    mode, juice = request.form["mode"], request.form["juice"]
    save(folder, {"analysis": {"mode": mode, "juice": juice}, "settings": {"exposure_us": EXPOSURE_US, "gain": GAIN,
                               "led_value": LED_ON_VALUE, "warmup_s": WARMUP_S},
                  "frames": []})
    with lock:
        set_led(False)
    return redirect(f"/run/{run}")


@app.get("/run/<run>")
def show(run):
    _, log = load(run)
    kinds = [f["kind"] for f in log["frames"]]
    step = ("done" if log.get("finished") else "dark" if "dark" not in kinds
            else "reference" if "reference" not in kinds
            else "recorded" if kinds.count("sample") and (request.args.get("recorded")
                 or kinds.count("sample") >= MAX_SAMPLES) else "samples")
    return render_template_string(PAGE, step=step, run=run, frames=log["frames"],
                                  count=kinds.count("sample"), max=MAX_SAMPLES,
                                  warmup=WARMUP_S, results=log.get("results"))


@app.post("/run/<run>/<action>")
def act(run, action):
    with lock:
        folder, log = load(run)
        kinds = [f["kind"] for f in log["frames"]]
        if log.get("finished"):
            return redirect(f"/run/{run}")
        if action == "dark" and "dark" not in kinds:
            set_led(False)
            time.sleep(1)
            shoot(folder, log, "dark", "dark")
            set_led(True)  # warm-up starts now
        elif action == "reference" and "dark" in kinds and "reference" not in kinds:
            set_led(True)
            time.sleep(max(0, WARMUP_S - (time.time() - led_on_since)))
            shoot(folder, log, "reference", "reference")
        elif action == "sample" and "reference" in kinds and kinds.count("sample") < MAX_SAMPLES:
            label = re.sub(r"[^A-Za-z0-9_-]+", "_", request.form.get("label", "").strip())
            number = kinds.count("sample") + 1
            set_led(True)
            shoot(folder, log, "sample",
                  f"sample_{number:02d}" + (f"_{label}" if label else ""), label)
            return redirect(f"/run/{run}?recorded=1")
        elif action == "end" and "reference" in kinds:
            if request.form.get("end_ref"):
                set_led(True)
                shoot(folder, log, "reference_end", "reference_end")
            set_led(False)
            if "analysis" in log:
                analyse(folder, log)
            log["finished"] = True
            save(folder, log)
    return redirect(f"/run/{run}")


@app.get("/run/<run>/download")
def download(run):
    folder, _ = load(run)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as z:
        for f in folder.iterdir():
            z.write(f, f"{run}/{f.name}")
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name=f"{run}.zip")


@atexit.register
def shutdown():
    if led:
        led.off()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
