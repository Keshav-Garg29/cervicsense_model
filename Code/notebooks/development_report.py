"""Tables, figures and measured observations for the development EDA notebook."""

import csv
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from PIL import Image
from scipy import ndimage

from src.data.download import DatasetConfig, patient_file
from src.data.eda import inspect_patient, read_maps, read_rgb, verified_patients
from src.data.labels import invasive_pixel_masks
from src.utils import EDA_RESULTS, UNLABELLED

Row = dict[str, Any]


def export_table(path: Path, rows: list[Row], fields: list[str]) -> None:
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def save(fig: Figure, out: Path, name: str) -> None:
    fig.savefig(out / name, dpi=140, bbox_inches="tight")
    plt.close(fig)


def label_coverage(out: Path, labels: list[Row], aligned: list[Row]) -> None:
    fig, axes = plt.subplots(2, 1, figsize=(9, 6), layout="constrained")
    for ax, field, title in zip(axes, ("patients", "pixels"), ("Patients", "Source pixels")):
        ax.bar([str(r["label"]) for r in labels], [r[field] for r in labels], color="#137b79")
        ax.set_ylabel(title)
    axes[1].set_xlabel("Original annotation label")
    fig.suptitle(f"Original labels before outlier exclusion · {len(aligned)} patients")
    save(fig, out, "labels.png")

    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    for index, field in enumerate(("labelled", "eligible", "outliers")):
        values = sorted(100 * r[field] / r["pixels"] for r in aligned)
        ax.scatter(np.arange(len(values)) + 1, values, s=12, label=field)
    ax.set(xlabel="Patient rank within each series", ylabel="Percentage of whole image",
           title=f"Annotation coverage · {len(aligned)} patients")
    ax.legend()
    save(fig, out, "coverage.png")


def plot_regions(out: Path, regions: list[Row], patients: int) -> None:
    fig, (area, location) = plt.subplots(1, 2, figsize=(9, 4), layout="constrained")
    ids = sorted({r["patient_id"] for r in regions})
    for patient in ids:
        points = [r for r in regions if r["patient_id"] == patient]
        area.scatter([patient] * len(points), [r["area_px"] for r in points], alpha=.75)
        location.scatter([r["center_x"] for r in points], [r["center_y"] for r in points],
                         label=patient, alpha=.75)
    if ids:
        area.set_yscale("log")
        location.legend(fontsize=8)
    area.tick_params(axis="x", labelrotation=30)
    area.set(ylabel="Marked area (native pixels)", xlabel="Patient")
    location.set(xlim=(0, 1), ylim=(1, 0), aspect="equal", xlabel="Fraction from left",
                 ylabel="Fraction from top", title="Region centres")
    fig.suptitle(f"{len(regions)} invasive markings · {len(ids)} of {patients} patients")
    save(fig, out, "regions.png")


def plot_lighting(out: Path, rgb_rows: list[Row], raw: Path) -> None:
    fig = plt.figure(figsize=(10, 6), layout="constrained")
    grid = fig.add_gridspec(2, 3)
    ax = fig.add_subplot(grid[0, :])
    ordered = sorted(rgb_rows, key=lambda r: r["brightness"])
    for field, color in zip(("red", "green", "blue", "brightness"),
                            ("#ba4946", "#2a8251", "#3e69b4", "#333333")):
        ax.plot(range(1, len(ordered) + 1), [r[field] for r in ordered], label=field, color=color)
    ax.set(xlabel="Patient ordered by brightness", ylabel="Whole-image mean (0–255)",
           title=f"Synthetic RGB variation · {len(ordered)} patients")
    ax.legend(ncols=4)
    if ordered:
        for col, index in enumerate((0, len(ordered) // 2, len(ordered) - 1)):
            row = ordered[index]
            ax = fig.add_subplot(grid[1, col])
            ax.imshow(read_rgb(patient_file(raw, row["patient_id"], "rgb_path")))
            ax.set_title(f"{row['patient_id']} · {row['brightness']:.1f}")
            ax.axis("off")
    save(fig, out, "lighting.png")


def alignment_sheets(out: Path, aligned: list[Row], raw: Path) -> None:
    """Overlay source label, outlier and eligible invasive boundaries on the photo."""
    for start in range(0, len(aligned), 12):
        batch = aligned[start:start + 12]
        fig, axes = plt.subplots(3, 4, figsize=(12, 9), layout="constrained")
        for ax in axes.flat:
            ax.axis("off")
        for ax, row in zip(axes.flat, batch):
            patient = row["patient_id"]
            rgb = read_rgb(patient_file(raw, patient, "rgb_path"))
            labels, outliers = read_maps(patient_file(raw, patient, "ground_truth_path"))
            positive, _ = invasive_pixel_masks(labels, outliers)
            source_edges = ndimage.maximum_filter(labels, 3) != ndimage.minimum_filter(labels, 3)
            rgb[source_edges & (labels != UNLABELLED)] = (255, 230, 0)
            rejected = outliers != 0
            rgb[ndimage.binary_dilation(rejected) ^ ndimage.binary_erosion(rejected)] = (255, 0, 200)
            rgb[ndimage.binary_dilation(positive) ^ ndimage.binary_erosion(positive)] = (0, 255, 255)
            ax.imshow(Image.fromarray(rgb).resize((320, 320), Image.Resampling.LANCZOS)
                      if rgb.shape[0] == rgb.shape[1] else rgb)
            ax.set_title(patient)
        fig.suptitle(f"Alignment review · {len(batch)} patients · yellow: labels, magenta: outliers, cyan: invasive")
        save(fig, out, f"alignment-{start // 12 + 1:02}.png")


def report(config: DatasetConfig) -> Path:
    patients = verified_patients(config)
    out = config.root / EDA_RESULTS
    out.mkdir(parents=True, exist_ok=True)
    # Complete the analysis before replacing any exports from a previous run.
    with TemporaryDirectory(dir=out) as temporary:
        staging = Path(temporary)
        write_report(config, patients, staging)
        obsolete = set(out.glob("alignment-[0-9][0-9].png")) - {
            out / sheet.name for sheet in staging.glob("alignment-*.png")
        }
        for artifact in staging.iterdir():
            artifact.replace(out / artifact.name)
        for sheet in obsolete:
            sheet.unlink()
    return out


def write_report(config: DatasetConfig, patients: list[str], out: Path) -> None:
    inventory: list[Row] = []
    regions: list[Row] = []
    pixels: Counter[int] = Counter()
    contributors: Counter[int] = Counter()
    for patient in patients:
        row, counts, markings = inspect_patient(config.raw_dir, patient)
        inventory.append(row)
        pixels.update(counts)
        contributors.update(counts.keys())
        regions.extend(dict(patient_id=patient, **mark) for mark in markings)
    aligned = [r for r in inventory if r["regions"] is not None]
    photos = [r for r in inventory if r["rgb_status"] == "OK"]
    label_rows = [dict(label=k, pixels=pixels[k], patients=contributors[k],
                       cohort_patients=len(aligned)) for k in sorted(pixels)]
    export_table(out / "patients.csv", inventory, [
        "patient_id", "rgb_status", "diagnosis_status", "annotation_status", "alignment",
        "width", "height", "pixels", "labelled", "eligible", "outliers", "regions",
        "red", "green", "blue", "brightness",
    ])
    export_table(out / "labels.csv", label_rows, ["label", "pixels", "patients", "cohort_patients"])
    export_table(out / "regions.csv", regions,
                 ["patient_id", "component", "area_px", "center_x", "center_y"])
    label_coverage(out, label_rows, aligned)
    plot_regions(out, regions, len(aligned))
    plot_lighting(out, photos, config.raw_dir)
    alignment_sheets(out, aligned, config.raw_dir)

    # Generate prose from exactly the same measurements used by the charts.
    findings = [
        "# HyCervix development findings",
        f"Of {len(patients)} development patients, {len(photos)} have readable RGB photos, "
        f"{sum(r['diagnosis_status'] == 'OK' for r in inventory)} have readable diagnoses and "
        f"{len(aligned)} have dimension-matched RGB and annotation pairs. "
        "The patient inventory records individual errors and missing measurements. "
        "Inspect the alignment sheets for spatial agreement.",
    ]
    if aligned:
        total = sum(r["pixels"] for r in aligned)
        sizes_by_patient = Counter((r["width"], r["height"]) for r in aligned)
        findings.append("Original image dimensions (width × height): "
                        + ", ".join(f"{w} × {h} in {n} patients" for (w, h), n in sorted(sizes_by_patient.items()))
                        + ". " + " · ".join(f"[Alignment sheet {i}]({path.name})"
                          for i, path in enumerate(sorted(out.glob("alignment-*.png")), 1)))
        findings.append(f"Across {len(aligned)} matched images, "
                        + ", ".join(f"{sum(r[k] for r in aligned) / total:.1%} of pixels are {k}"
                                    for k in ("labelled", "eligible", "outliers"))
                        + ". These categories overlap. "
                        + f"{sum(r['eligible'] == 0 for r in aligned)} images have zero eligible pixels. "
                        "Check fold-level supervision before training. [Coverage](coverage.png) · [Labels](labels.png)")
    if regions:
        sizes = [r["area_px"] for r in regions]
        xs = [r["center_x"] for r in regions]
        ys = [r["center_y"] for r in regions]
        findings.append(f"{len(regions)} eight-connected markings occur in "
                        f"{len(set(r['patient_id'] for r in regions))} of {len(aligned)} patients. "
                        f"Area ranges from {min(sizes):,} to {max(sizes):,} native pixels "
                        f"(median {np.median(sizes):,.1f}). Centres span {min(xs):.0%}–{max(xs):.0%} "
                        f"of image width from the left and {min(ys):.0%}–{max(ys):.0%} of height from the top. "
                        "Check the smallest markings after resizing "
                        "and preserve the whole image. Components describe annotations and can include "
                        "disconnected pieces of one lesion. [Sizes and locations](regions.png)")
    else:
        findings.append(f"Zero eligible invasive markings among {len(aligned)} matched patients. [Regions](regions.png)")
    if photos:
        brightness = [r["brightness"] for r in photos]
        findings.append(f"Mean whole-photo brightness ranges from {min(brightness):.1f} to "
                        f"{max(brightness):.1f} on a 0–255 scale across {len(photos)} synthetic RGB photos "
                        "(weighted RGB luma). Use the channel curves to check encoder normalization and "
                        "compare any training-only colour augmentation with observed variation. "
                        "Intended-camera lighting requires separate evidence. [Colour and examples](lighting.png)")
    (out / "findings.md").write_text("\n\n".join(findings) + "\n", encoding="utf-8")
