import csv
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from sklearn.model_selection import GroupKFold


DEVELOPMENT = "development"
FINAL_TEST = "final_test"
OFFICIAL_SPLITS = {"Train": DEVELOPMENT, "Test": FINAL_TEST}


@dataclass(frozen=True)
class Patient:
    patient_id: str
    official_group: str
    split: str


def read_patients(clinical_csv: Path, patient_count: int) -> list[Patient]:
    """Read the official split and verify it against the published patient roster."""
    expected_ids = [f"Patient_{number}" for number in range(1, patient_count + 1)]
    patients = {}
    with clinical_csv.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, delimiter=";")
        if not {"AnonID", "Group"}.issubset(reader.fieldnames or []):
            raise ValueError("The clinical CSV is missing AnonID or Group.")
        for row in reader:
            patient_id = (row["AnonID"] or "").strip()
            official_group = (row["Group"] or "").strip()
            if patient_id not in expected_ids:
                raise ValueError(f"Unexpected patient ID on CSV line {reader.line_num}: {patient_id!r}")
            if patient_id in patients:
                raise ValueError(f"Duplicate patient ID: {patient_id}")
            if official_group not in OFFICIAL_SPLITS:
                raise ValueError(f"{patient_id}: missing or unknown official Group {official_group!r}")
            patients[patient_id] = Patient(patient_id, official_group, OFFICIAL_SPLITS[official_group])

    missing_ids = set(expected_ids) - patients.keys()
    if missing_ids:
        raise ValueError(f"Missing patient IDs: {', '.join(sorted(missing_ids))}")
    if {patient.split for patient in patients.values()} != {DEVELOPMENT, FINAL_TEST}:
        raise ValueError("The official split must contain both development and final-test patients.")
    return [patients[patient_id] for patient_id in expected_ids]


def development_folds(patients: Sequence[Patient], n_splits: int) -> dict[str, int]:
    """Assign each development patient to one validation fold."""
    development = [patient.patient_id for patient in patients if patient.split == DEVELOPMENT]
    final_test = {patient.patient_id for patient in patients if patient.split == FINAL_TEST}
    if set(development) & final_test or len(set(development)) != len(development):
        raise ValueError("Development and final-test membership must be disjoint and unique.")

    # All other development patients are implicit training members for each fold.
    assignments: dict[str, int] = {}
    splitter = GroupKFold(n_splits=n_splits)
    for fold, (train_indices, validation_indices) in enumerate(
        splitter.split(development, groups=development), start=1
    ):
        training = {development[index] for index in train_indices}
        validation = {development[index] for index in validation_indices}
        if training & validation or training | validation != set(development):
            raise ValueError(f"Fold {fold} does not partition the development patients.")
        if validation & assignments.keys():
            raise ValueError(f"Fold {fold} assigns a patient to validation twice.")
        assignments.update(dict.fromkeys(validation, fold))
    if assignments.keys() != set(development):
        raise ValueError("A development patient has no validation fold.")
    return assignments


def read_fold_assignments(path: Path, fold_count: int) -> dict[str, int]:
    with path.open(encoding="utf-8-sig", newline="") as stream:
        folds = {r["patient_id"]: int(r["validation_fold"]) for r in csv.DictReader(stream)}
    if set(folds.values()) != set(range(1, fold_count + 1)):
        raise ValueError("Fold assignments disagree with the configured development folds.")
    return folds


def write_csv(path: Path, header: Sequence[str], rows: Iterable[Sequence[str | int]]) -> None:
    """Replace an export only after all rows have been written."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=path.parent) as staging:
        staged = Path(staging) / path.name
        with staged.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
        staged.replace(path)
