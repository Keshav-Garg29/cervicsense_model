"""Audit the reference labels for the invasive carcinoma patient benchmark."""

import argparse
import csv
import json
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from src.data.download import load_config, patient_file
from src.data.splits import DEVELOPMENT, OFFICIAL_SPLITS, read_patients
from src.utils import DEFAULT_CONFIG_PATH


INVASIVE = "Invasive Carcinoma"
HEALTHY = "Healthy"
DIAGNOSES = {
    name.casefold(): name for name in (INVASIVE, HEALTHY, "CIN 1", "CIN 2", "CIN 3", "HPV Infection")
}
CLINICAL_FIELDS = {"AnonID", "Group", "DefinitiveDiagnostic", "BiopsyResult", "HPVTest", "ColposcopyResult"}
MANIFEST_FIELDS = {"patient_id", "official_group", "split", "diagnosis_path"}


@dataclass(frozen=True)
class PatientReference:
    patient_id: str
    diagnosis: str | None
    label: Literal[0, 1] | None
    exclusion_reason: str | None = None


def _normalize(value: str | None) -> str:
    return " ".join((value or "").casefold().split())


def _resolve_reference(patient_id: str, path: Path, row: dict[str, str]) -> PatientReference:
    # Cross-check the candidate diagnosis before applying cohort eligibility criteria.
    try:
        diagnosis = DIAGNOSES.get(_normalize(path.read_text(encoding="utf-8-sig")))
    except (OSError, UnicodeError):
        return PatientReference(patient_id, None, None, "diagnosis_file_unavailable")
    if diagnosis is None:
        return PatientReference(patient_id, None, None, "diagnosis_unrecognized")
    definitive = DIAGNOSES.get(_normalize(row["DefinitiveDiagnostic"]))
    if definitive is None:
        return PatientReference(patient_id, diagnosis, None, "definitive_diagnosis_unverified")
    if diagnosis != definitive:
        return PatientReference(patient_id, diagnosis, None, "diagnosis_disagreement")

    # The primary comparison requires invasive pathology or the release's healthy reference.
    biopsy = _normalize(row["BiopsyResult"])
    if diagnosis == INVASIVE:
        if biopsy == INVASIVE.casefold():
            return PatientReference(patient_id, diagnosis, 1)
        reason = "biopsy_disagreement" if biopsy in {*DIAGNOSES, "normal"} else "biopsy_unverified"
        return PatientReference(patient_id, diagnosis, None, reason)
    if diagnosis == HEALTHY:
        if biopsy in DIAGNOSES and biopsy != HEALTHY.casefold():
            return PatientReference(patient_id, diagnosis, None, "biopsy_disagreement")
        if (
            biopsy in {"no", "normal"}
            and _normalize(row["HPVTest"]) == "hpv negative"
            and _normalize(row["ColposcopyResult"]) == "normal"
        ):
            return PatientReference(patient_id, diagnosis, 0)
        return PatientReference(patient_id, diagnosis, None, "normal_reference_unverified")
    return PatientReference(patient_id, diagnosis, None, "outside_primary_comparison")


def read_patient_references(
    clinical_csv: Path, manifest: Path, workspace: Path, *, raw_dir: Path, patient_count: int, split: str
) -> list[PatientReference]:
    """Join one verified manifest cohort to the release CSV without opening other diagnoses."""
    if split not in OFFICIAL_SPLITS.values():
        raise ValueError(f"Unknown benchmark split: {split!r}")
    with manifest.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not MANIFEST_FIELDS.issubset(reader.fieldnames or []):
            raise ValueError("The patient manifest is missing required reference columns.")
        members = [row for row in reader if row["split"] == split]
    member_ids = {row["patient_id"] for row in members}
    if not member_ids or len(member_ids) != len(members):
        raise ValueError(f"The manifest must contain unique patient IDs for {split}.")
    official_ids = {
        patient.patient_id for patient in read_patients(clinical_csv, patient_count) if patient.split == split
    }
    if member_ids != official_ids:
        missing = sorted(official_ids - member_ids)
        unexpected = sorted(member_ids - official_ids)
        raise ValueError(
            f"Incorrect {split} manifest membership (missing: {', '.join(missing)}, "
            f"unexpected: {', '.join(unexpected)})."
        )

    # Join by AnonID and check the official group before reading a patient's diagnosis.
    clinical = {}
    with clinical_csv.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, delimiter=";")
        if not CLINICAL_FIELDS.issubset(reader.fieldnames or []):
            raise ValueError("The clinical CSV is missing required reference columns.")
        for clinical_row in reader:
            patient_id = (clinical_row["AnonID"] or "").strip()
            if patient_id in member_ids:
                if patient_id in clinical:
                    raise ValueError(f"Duplicate clinical reference for {patient_id}.")
                clinical[patient_id] = clinical_row

    references = []
    workspace = workspace.resolve()
    raw_dir = raw_dir.resolve()
    for member in members:
        patient_id = member["patient_id"]
        row = clinical.get(patient_id)
        group = (row["Group"] or "").strip() if row is not None else ""
        if row is None or group != member["official_group"] or OFFICIAL_SPLITS.get(group) != split:
            raise ValueError(f"{patient_id}: manifest and clinical CSV group do not agree.")
        path = (workspace / member["diagnosis_path"]).resolve()
        expected_path = patient_file(raw_dir, patient_id, "diagnosis_path")
        if path != expected_path or not path.is_relative_to(workspace):
            raise ValueError(f"{patient_id}: diagnosis path does not match the canonical patient file.")
        references.append(_resolve_reference(patient_id, path, row))
    return references


def summarize_patient_references(references: Sequence[PatientReference]) -> dict[str, int | dict[str, int]]:
    """Count benchmark labels and the primary reason for each excluded patient."""
    return {
        "eligible_positive": sum(reference.label == 1 for reference in references),
        "eligible_negative": sum(reference.label == 0 for reference in references),
        "excluded": dict(Counter(
            row.exclusion_reason for row in references if row.exclusion_reason is not None
        )),
    }


def main() -> None:
    """Print the development cohort audit for the verified dataset configuration."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    config = load_config(parser.parse_args().config)
    references = read_patient_references(
        config.raw_dir / config.clinical_csv, config.patient_manifest, config.root,
        raw_dir=config.raw_dir, patient_count=config.patient_count, split=DEVELOPMENT,
    )
    print(json.dumps(summarize_patient_references(references), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
