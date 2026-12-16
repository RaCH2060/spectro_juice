#!/usr/bin/env python3
"""Estimate juice fraction with the notebook-trained errors-in-variables fit.

The sample's folder must also contain ``dark.dng`` and ``reference.dng``.
Keep ``prediction_models.joblib`` beside this script.
"""

import argparse
import json
from pathlib import Path

import joblib
import numpy as np
import rawpy


CALIBRATION = (-2.96623392e-04, 6.89397506e-01, 2.66230802e02)
VALID_PIXEL_RANGE = (214, 924)
BAND_HALF_WIDTHS = {400: 7.9, 450: 4.6, 525: 7.5, 625: 3.0, 650: 11.4}
SATURATION = 3.0
WAVELENGTH_BY_JUICE = {
    "blackcurrant": 525,
    "cranberry": 525,
    "pineapple": 525,
    "apple": 450,
    "orange": 525,
}
MODEL_FILE = Path(__file__).with_name("prediction_models.joblib")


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


def _invert_plateau(absorption, parameters, fraction_min, fraction_max):
    baseline, amplitude, rate = parameters
    if np.isclose(amplitude, 0.0) or rate <= 0:
        raise ValueError("The fitted plateau curve cannot be inverted.")

    def plateau(fraction):
        return baseline + amplitude * (1 - np.exp(-rate * fraction))

    endpoint_absorption = plateau(np.array([fraction_min, fraction_max]))
    bounded_absorption = np.clip(
        absorption, endpoint_absorption.min(), endpoint_absorption.max()
    )
    ratio = 1 - (bounded_absorption - baseline) / amplitude
    ratio = np.clip(ratio, np.finfo(float).tiny, 1.0)
    predicted_fraction = -np.log(ratio) / rate
    return float(np.clip(predicted_fraction, fraction_min, fraction_max))


def predict_concentration(sample_path, juice):
    if juice not in WAVELENGTH_BY_JUICE:
        raise ValueError(f"Unknown juice {juice!r}; choose from {', '.join(WAVELENGTH_BY_JUICE)}.")
    if not MODEL_FILE.is_file():
        raise FileNotFoundError(
            f"Model artifact not found: {MODEL_FILE}. Keep it beside this script."
        )
    bundle = joblib.load(MODEL_FILE)["regression"][juice]
    spectrum, pixel, wavelength = _absorption_spectrum(sample_path)
    absorption = _broad_absorption(
        spectrum, pixel, wavelength, WAVELENGTH_BY_JUICE[juice]
    )
    parameters = np.asarray(bundle["parameters"], dtype=float)
    concentration = _invert_plateau(
        absorption,
        parameters,
        bundle["fraction_min"],
        bundle["fraction_max"],
    )
    return {
        "file": str(sample_path),
        "juice": juice,
        "broad_absorption": absorption,
        "predicted_juice_fraction": concentration,
        "model_range": [bundle["fraction_min"], bundle["fraction_max"]],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("filepath", type=Path, help="sample .dng file")
    parser.add_argument(
        "--juice",
        required=True,
        choices=tuple(WAVELENGTH_BY_JUICE),
        help="known juice type for the corresponding regression model",
    )
    args = parser.parse_args()
    print(json.dumps(predict_concentration(args.filepath.resolve(), args.juice), indent=2))


if __name__ == "__main__":
    main()
