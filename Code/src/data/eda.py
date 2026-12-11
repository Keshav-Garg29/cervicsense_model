"""Inspect the verified HyCervix development cohort at native resolution."""

import csv
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.io import loadmat

from src.data.download import DatasetConfig, PATIENT_FILE_SUFFIXES, patient_file
from src.data.labels import invasive_pixel_masks
from src.data.splits import DEVELOPMENT, OFFICIAL_SPLITS, read_patients
from src.utils import UNLABELLED


def development_rows(rows: list[dict[str, str]], fold_ids: list[str]) -> list[dict[str, str]]:
    """Validate both membership lists before opening any patient file."""
    ids = [row["patient_id"] for row in rows]
    if len(ids) != len(set(ids)) or len(fold_ids) != len(set(fold_ids)):
        raise ValueError("Duplicate patient in a split manifest.")
    for row in rows:
        if OFFICIAL_SPLITS.get(row["official_group"]) != row["split"]:
            raise ValueError(f"Split disagrees with official group for {row['patient_id']}.")
    development = [row for row in rows if row["split"] == DEVELOPMENT]
    if not development or {row["patient_id"] for row in development} != set(fold_ids):
        raise ValueError("Development and fold membership disagree or are empty.")
    return development


def verified_patients(config: DatasetConfig) -> list[str]:
    """Read split metadata and verify that development paths belong to each patient."""
    with config.patient_manifest.open(newline="", encoding="utf-8-sig") as manifest:
        with config.fold_manifest.open(newline="", encoding="utf-8-sig") as folds:
            rows = development_rows(list(csv.DictReader(manifest)),
                                    [r["patient_id"] for r in csv.DictReader(folds)])
    official = read_patients(config.raw_dir / config.clinical_csv, config.patient_count)
    if {r["patient_id"] for r in rows} != {p.patient_id for p in official if p.split == DEVELOPMENT}:
        raise ValueError("Development membership disagrees with the official clinical CSV.")
    for row in rows:
        for kind in PATIENT_FILE_SUFFIXES:
            expected = patient_file(config.raw_dir, row["patient_id"], kind)
            if (config.root / row[kind]).resolve() != expected.resolve():
                raise ValueError(f"Unexpected {kind} path for {row['patient_id']}.")
    return [row["patient_id"] for row in rows]


def read_rgb(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        if image.mode != "RGB":
            raise ValueError(f"Expected RGB, found {image.mode}")
        return np.array(image)


def read_maps(path: Path) -> tuple[np.ndarray, np.ndarray]:
    maps = loadmat(path, variable_names=["annotation_map", "mask_outliers"])
    return maps["annotation_map"], maps["mask_outliers"]


def region_sizes(positive: np.ndarray) -> list[dict[str, Any]]:
    """Measure eight-connected invasive markings in native image coordinates."""
    components, _ = ndimage.label(positive, structure=np.ones((3, 3)))
    height, width = positive.shape
    regions = []
    for index, bounds in enumerate(ndimage.find_objects(components), start=1):
        ys, xs = np.nonzero(components[bounds] == index)
        regions.append(dict(component=index, area_px=len(xs),
                            center_x=(xs.mean() + bounds[1].start + 0.5) / width,
                            center_y=(ys.mean() + bounds[0].start + 0.5) / height))
    return regions


def inspect_patient(raw: Path, patient: str) -> tuple[dict[str, Any], dict[int, int], list[dict[str, Any]]]:
    """Keep independent file statuses and leave unavailable measurements blank."""
    row: dict[str, Any] = dict(patient_id=patient, regions=None)
    counts: dict[int, int] = {}
    regions: list[dict[str, Any]] = []
    rgb = None
    try:
        rgb = read_rgb(patient_file(raw, patient, "rgb_path"))
        row["height"], row["width"] = rgb.shape[:2]
        channels = rgb.mean(axis=(0, 1))
        row.update(zip(("red", "green", "blue"), channels))
        row["brightness"] = channels @ [0.2126, 0.7152, 0.0722]
        row["rgb_status"] = "OK"
    except (OSError, ValueError) as error:
        row["rgb_status"] = f"Error: {error}"
    try:
        text = patient_file(raw, patient, "diagnosis_path").read_text(encoding="utf-8-sig")
        row["diagnosis_status"] = "OK" if text.strip() else "Error: empty diagnosis"
    except (OSError, UnicodeError) as error:
        row["diagnosis_status"] = f"Error: {error}"
    try:
        labels, outliers = read_maps(patient_file(raw, patient, "ground_truth_path"))
        positive, eligible = invasive_pixel_masks(labels, outliers)
    except Exception as error:
        # SciPy raises several format-specific exceptions for corrupt or truncated MAT files.
        row["annotation_status"] = f"Error: {error}"
        return row, counts, regions

    row["annotation_status"] = "OK"
    if rgb is None or labels.shape != rgb.shape[:2]:
        row["alignment"] = "RGB unavailable" if rgb is None else "Dimensions differ"
        return row, counts, regions

    row["alignment"] = "Dimensions match"
    values, frequencies = np.unique(labels, return_counts=True)
    counts = dict(zip(map(int, values), map(int, frequencies)))
    regions = region_sizes(positive)
    row.update(pixels=labels.size, labelled=np.count_nonzero(labels != UNLABELLED),
               outliers=np.count_nonzero(outliers), eligible=np.count_nonzero(eligible),
               regions=len(regions))
    return row, counts, regions
