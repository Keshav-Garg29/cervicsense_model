"""Stream native-resolution training views after the patient split."""

import csv
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import yaml

from src.data.download import load_config, patient_file
from src.data.eda import read_maps, read_rgb, verified_patients
from src.data.labels import invasive_pixel_masks
from src.utils import DEFAULT_CONFIG_PATH


@dataclass(frozen=True)
class TrainingView:
    patient_id: str
    rotation_degrees: int
    rgb: np.ndarray
    positive: np.ndarray
    eligible: np.ndarray


def training_views(*, validation_fold: int | None, config_path: Path = DEFAULT_CONFIG_PATH) -> Iterator[TrainingView]:
    """Exclude the validation fold before loading images. Use None for the final development fit."""
    config = load_config(config_path)
    with config_path.open(encoding="utf-8") as stream:
        angles = yaml.safe_load(stream)["training"]["rotation_degrees"]
    if not angles or 0 not in angles or len(set(angles)) != len(angles) or any(
        type(a) is not int or a not in (0, 90, 180, 270) for a in angles
    ):
        raise ValueError("Training rotations must be distinct quarter turns and include the original.")

    # Verify development membership against the official clinical CSV before opening any patient files.
    patients = verified_patients(config)
    with config.fold_manifest.open(encoding="utf-8-sig", newline="") as stream:
        folds = {r["patient_id"]: int(r["validation_fold"]) for r in csv.DictReader(stream)}
    if set(folds.values()) != set(range(1, config.development_folds + 1)):
        raise ValueError("Fold assignments disagree with the configured development folds.")
    if validation_fold is not None and validation_fold not in folds.values():
        raise ValueError("Unknown validation fold.")

    for patient in patients:
        if folds[patient] == validation_fold:
            continue
        labels, outliers = read_maps(patient_file(config.raw_dir, patient, "ground_truth_path"))
        positive, eligible = invasive_pixel_masks(labels, outliers)
        if not eligible.any():
            continue
        rgb = read_rgb(patient_file(config.raw_dir, patient, "rgb_path"))
        if rgb.shape[:2] != labels.shape:
            raise ValueError(f"{patient}: RGB and annotation dimensions differ.")

        # Rotate whole pixel grids together without interpolation or cropping.
        for angle in angles:
            turns = angle // 90
            photo, target, mask = (np.rot90(a, turns).copy() for a in (rgb, positive, eligible))
            yield TrainingView(patient, angle, photo, target, mask)
