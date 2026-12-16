#!/usr/bin/env python3
"""Classify one spectrometer DNG using the notebook-trained bootstrap ensemble.

The sample's folder must also contain ``dark.dng`` and ``reference.dng``.
Keep ``prediction_models.joblib`` beside this script.
"""

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import rawpy
from scipy.special import softmax
from scipy.stats import entropy


CALIBRATION = (-2.96623392e-04, 6.89397506e-01, 2.66230802e02)
VALID_PIXEL_RANGE = (214, 924)
BAND_HALF_WIDTHS = {400: 7.9, 450: 4.6, 525: 7.5, 625: 3.0, 650: 11.4}
SATURATION = 3.0
FEATURE_CENTERS = (400, 450, 525, 625, 650)
MODEL_FILE = Path(__file__).with_name("prediction_models.joblib")
EPSILON = 1e-12


def _signal_from_dng(path):
    raw = rawpy.imread(str(path))
    try:
        image = raw.raw_image_visible.astype(float)
        image -= np.mean(raw.black_level_per_channel)
        height, width = image.shape
        image = image[: height // 2 * 2, : width // 2 * 2]

        red = image[1::2, 1::2]
        green_1 = image[1::2, 0::2]
        green_2 = image[0::2, 1::2]
        blue = image[0::2, 0::2]
        signal = (red + green_1 + green_2 + blue).mean(axis=0)
        return signal, width
    finally:
        raw.close()


def _absorption_spectrum(sample_path):
    folder = sample_path.parent
    dark_path = folder / "dark.dng"
    reference_path = folder / "reference.dng"
    for required in (sample_path, dark_path, reference_path):
        if not required.is_file():
            raise FileNotFoundError(f"Required DNG file not found: {required}")

    sample, sample_width = _signal_from_dng(sample_path)
    dark, dark_width = _signal_from_dng(dark_path)
    reference, reference_width = _signal_from_dng(reference_path)
    if len({sample_width, dark_width, reference_width}) != 1:
        raise ValueError("Sample, dark, and reference DNG files must have matching widths.")

    numerator = sample - dark
    denominator = reference - dark
    if np.any(numerator <= 0) or np.any(denominator <= 0):
        raise ValueError("Invalid sample/reference signal after dark subtraction.")
    spectrum = -np.log10(numerator / denominator)[::-1]

    pixel = np.arange(0, sample_width / 2)
    a, b, c = CALIBRATION
    wavelength = a * pixel**2 + b * pixel + c
    return spectrum, pixel, wavelength


def _broad_absorption(spectrum, pixel, wavelength, center):
    usable = (pixel >= VALID_PIXEL_RANGE[0]) & (pixel <= VALID_PIXEL_RANGE[1])
    low, high = center - BAND_HALF_WIDTHS[center], center + BAND_HALF_WIDTHS[center]
    usable &= (wavelength >= low) & (wavelength <= high)
    if np.count_nonzero(usable) < 2:
        raise ValueError(f"Band at {center} nm contains fewer than two usable pixels.")

    order = np.argsort(wavelength[usable])
    x = wavelength[usable][order]
    y = spectrum[usable][order]
    if not np.isfinite(y).all() or np.any(y >= SATURATION):
        raise ValueError(f"Absorption band at {center} nm is saturated or non-finite.")
    trapezoid = getattr(np, "trapezoid", np.trapz)
    return float(trapezoid(y, x))


def extract_features(sample_path, centers=FEATURE_CENTERS):
    spectrum, pixel, wavelength = _absorption_spectrum(sample_path)
    return np.asarray(
        [_broad_absorption(spectrum, pixel, wavelength, center) for center in centers],
        dtype=float,
    )


def classify(sample_path):
    if not MODEL_FILE.is_file():
        raise FileNotFoundError(
            f"Model artifact not found: {MODEL_FILE}. Keep it beside this script."
        )
    bundle = joblib.load(MODEL_FILE)["classifier"]
    feature_columns = bundle["feature_columns"]
    if tuple(int(name.rsplit("_", 1)[1]) for name in feature_columns) != FEATURE_CENTERS:
        raise ValueError("Classifier feature configuration does not match this script.")

    features = extract_features(sample_path)
    if not np.isfinite(features).all():
        raise ValueError("Extracted classifier features contain non-finite values.")
    input_frame = pd.DataFrame([features], columns=feature_columns)
    class_names = bundle["class_names"]
    probabilities = np.empty((len(bundle["models"]), len(class_names)), dtype=float)
    class_to_index = {name: index for index, name in enumerate(class_names)}

    for model_index, model in enumerate(bundle["models"]):
        model_probabilities = model.predict_proba(input_frame)[0]
        ordered = np.zeros(len(class_names), dtype=float)
        for model_class, probability in zip(model.classes_, model_probabilities):
            ordered[class_to_index[model_class]] = probability
        probabilities[model_index] = softmax(
            np.log(np.clip(ordered, EPSILON, 1.0)) / bundle["temperature"]
        )

    mean_probabilities = probabilities.mean(axis=0)
    confidence = float(mean_probabilities.max())
    disagreement = max(
        float(entropy(mean_probabilities) - entropy(probabilities, axis=1).mean()),
        0.0,
    )
    winning_class = class_names[int(mean_probabilities.argmax())]

    if disagreement > bundle["disagreement_threshold"]:
        decision = "No prediction"
        result_classes = {}
        predicted_juice = None
    elif confidence >= bundle["confidence_threshold"]:
        decision = "Direct prediction"
        result_classes = {winning_class: confidence}
        predicted_juice = winning_class
    else:
        decision = "Output non-zero classes"
        result_classes = {
            name: float(probability)
            for name, probability in zip(class_names, mean_probabilities)
            if probability > 1e-6
        }
        predicted_juice = None

    return {
        "file": str(sample_path),
        "decision": decision,
        "predicted_juice": predicted_juice,
        "confidence": confidence,
        "disagreement_nats": disagreement,
        "class_probabilities": result_classes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filepath", type=Path, help="sample .dng file")
    args = parser.parse_args()
    print(json.dumps(classify(args.filepath.resolve()), indent=2))


if __name__ == "__main__":
    main()
