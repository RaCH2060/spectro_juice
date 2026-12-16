#!/usr/bin/env python3
"""One run = dark + reference + up to N samples, with fixed camera settings."""
import argparse
import json
import os
import re
import time
from datetime import datetime

import serial
from picamera2 import Picamera2

LED_PORT = "/dev/serial0"
LED_ON_VALUE = 0.3  # 0-1.0 corresponds to 0-100 mA; keep at or below 0.3


class Led:
    def __init__(self):
        self.s = serial.Serial(LED_PORT, 115200, timeout=2)

    def set(self, value):
        self.s.write(f"led_cc {value}\n".encode())
        return self.s.readline().decode().strip()

    def on(self):
        return self.set(LED_ON_VALUE)

    def off(self):
        return self.set(0)


def make_camera(exposure_us, gain):
    cam = Picamera2()
    config = cam.create_still_configuration(
        raw={"size": cam.sensor_resolution},
        controls={
            "ExposureTime": exposure_us,
            "AnalogueGain": gain,
            "AeEnable": False,
            "AwbEnable": False,
            "ColourGains": (1.0, 1.0),
        },
    )
    cam.configure(config)
    cam.start()
    time.sleep(2)
    return cam


def capture(cam, base):
    request = cam.capture_request()
    request.save_dng(base + ".dng")
    request.save("main", base + ".jpg")
    arr = request.make_array("main")
    request.release()
    stats = {
        "jpeg_peak": int(arr.max()),
        "jpeg_saturated_pct": round(float((arr >= 250).mean() * 100), 3),
        "jpeg_mean": round(float(arr.mean()), 1),
    }
    print(f"  saved {os.path.basename(base)}  peak={stats['jpeg_peak']}/255  "
          f"saturated={stats['jpeg_saturated_pct']}%  mean={stats['jpeg_mean']}")
    return stats


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--name", default="run")
    p.add_argument("--exposure", type=int, default=20000, help="exposure time in microseconds")
    p.add_argument("--gain", type=float, default=1.0)
    p.add_argument("--max-samples", type=int, default=30)
    p.add_argument("--warmup", type=int, default=60, help="LED warm-up in seconds before the reference")
    p.add_argument("--end-ref", action="store_true", help="take a second reference at the end to check drift")
    a = p.parse_args()

    folder = f"runs/{a.name}_{datetime.now():%Y%m%d_%H%M%S}"
    os.makedirs(folder)
    log = {"settings": {"exposure_us": a.exposure, "gain": a.gain,
                        "led_value": LED_ON_VALUE, "warmup_s": a.warmup},
           "frames": []}

    def record(kind, base, stats, label=""):
        log["frames"].append({"kind": kind, "file": os.path.basename(base), "label": label,
                              "time": datetime.now().isoformat(timespec="seconds"), **stats})
        with open(f"{folder}/log.json", "w") as f:
            json.dump(log, f, indent=2)

    led = Led()
    cam = make_camera(a.exposure, a.gain)
    try:
        led.off()
        input("\nDARK: the LED is off. Set up the light path as it will be during the "
              "measurements (covered or enclosed), then press Enter... ")
        time.sleep(1)
        base = f"{folder}/dark"
        record("dark", base, capture(cam, base))

        led.on()
        print(f"\nLED on. Warming up for {a.warmup} s...")
        time.sleep(a.warmup)
        input("REFERENCE: put the blank in place, then press Enter... ")
        base = f"{folder}/reference"
        record("reference", base, capture(cam, base))

        for i in range(1, a.max_samples + 1):
            entry = input(f"\nSAMPLE {i}/{a.max_samples}: put the sample in place. Press Enter to "
                          f"capture (or type a short label first), or q + Enter to finish: ").strip()
            if entry.lower() == "q":
                break
            label = re.sub(r"[^A-Za-z0-9_-]+", "_", entry)
            base = f"{folder}/sample_{i:02d}" + (f"_{label}" if label else "")
            record("sample", base, capture(cam, base), label)

        if a.end_ref:
            input("\nEND REFERENCE: put the blank back in place, then press Enter... ")
            base = f"{folder}/reference_end"
            record("reference_end", base, capture(cam, base))

        print(f"\nDone. Files are in {folder}")
    finally:
        led.off()
        cam.stop()
        cam.close()
        with open(f"{folder}/log.json", "w") as f:
            json.dump(log, f, indent=2)


if __name__ == "__main__":
    main()
