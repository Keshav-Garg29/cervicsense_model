"""Import the HyCervix RGB dataset files and export the verified patient split."""

import argparse
import shutil
import sys
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory, TemporaryFile
from typing import BinaryIO, cast
from zipfile import BadZipFile, ZipFile

import requests
import yaml
from remotezip import RemoteZip, RemoteZipError
from urllib3.exceptions import HTTPError as RangeReadError

from src.data.splits import DEVELOPMENT, FINAL_TEST, Patient, development_folds, read_patients, write_csv
from src.utils import DEFAULT_CONFIG_PATH


PATIENT_FILE_SUFFIXES = {
    "rgb_path": "_RGB.png",
    "ground_truth_path": "_GT.mat",
    "diagnosis_path": "_Diagnostic.txt",
}
HTTP_TIMEOUT = (10, 60)
ZIP_END_RECORD_SIZE = 22


@dataclass(frozen=True)
class DatasetConfig:
    root: Path
    files_url: str
    clinical_csv: str
    patient_count: int
    raw_dir: Path
    tmp_dir: Path
    patient_manifest: Path
    fold_manifest: Path
    development_folds: int

    def file_url(self, filename: str) -> str:
        return f"{self.files_url.rstrip('/')}/{filename}?download=1"


def load_config(path: Path) -> DatasetConfig:
    """Resolve configured paths from the workspace containing the configs directory."""
    root = path.resolve().parent.parent
    with path.open(encoding="utf-8") as stream:
        settings = yaml.safe_load(stream)["dataset"]
    return DatasetConfig(
        root=root,
        files_url=settings["files_url"],
        clinical_csv=settings["clinical_csv"],
        patient_count=settings["patient_count"],
        raw_dir=root / settings["raw_dir"],
        tmp_dir=root / settings["tmp_dir"],
        patient_manifest=root / settings["patient_manifest"],
        fold_manifest=root / settings["fold_manifest"],
        development_folds=settings["development_folds"],
    )


def stream_download(session: requests.Session, url: str, stream: BinaryIO) -> None:
    """Stream a complete response, surfacing partial or empty transfers."""
    with session.get(url, stream=True, timeout=HTTP_TIMEOUT) as response:
        response.raise_for_status()
        if response.status_code != 200:
            raise ValueError(f"Expected a complete response from {url}.")
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            stream.write(chunk)
    if stream.tell() == 0:
        raise ValueError(f"Received an empty download from {url}.")


def download_file(session: requests.Session, url: str, destination: Path) -> None:
    """Publish a downloaded file only after the transfer succeeds."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as staging:
        staged_file = Path(staging) / destination.name
        with staged_file.open("wb") as stream:
            stream_download(session, url, stream)
        staged_file.replace(destination)


def patient_file(raw_dir: Path, patient_id: str, kind: str) -> Path:
    """Return the canonical path for a retained HyCervix patient file."""
    return raw_dir / patient_id / f"{patient_id}{PATIENT_FILE_SUFFIXES[kind]}"


def patient_files(raw_dir: Path, patient_id: str) -> tuple[Path, ...]:
    return tuple(patient_file(raw_dir, patient_id, kind) for kind in PATIENT_FILE_SUFFIXES)


def extract_patient_files(archive: ZipFile, destinations: tuple[Path, ...], staging: Path) -> None:
    """Read only the allowed entries and validate them before publishing any output."""
    for destination in destinations:
        matches = [
            member for member in archive.infolist()
            if not member.is_dir() and PurePosixPath(member.filename).name == destination.name
        ]
        if len(matches) != 1 or matches[0].file_size == 0:
            raise ValueError(f"Expected one nonempty archive member named {destination.name}.")
        with archive.open(matches[0]) as source, (staging / destination.name).open("wb") as stream:
            shutil.copyfileobj(source, stream)


def import_patient(config: DatasetConfig, session: requests.Session, patient: Patient) -> str:
    """Import one patient, falling back to a temporary ZIP if range requests fail."""
    destinations = patient_files(config.raw_dir, patient.patient_id)
    if all(path.is_file() and path.stat().st_size > 0 for path in destinations):
        return "already present"

    config.tmp_dir.mkdir(parents=True, exist_ok=True)
    archive_name = f"{patient.patient_id}.zip"
    url = config.file_url(archive_name)
    with TemporaryDirectory(dir=config.tmp_dir, prefix=f"{patient.patient_id}-") as temporary:
        staging = Path(temporary)
        method = "selective ZIP reads"
        try:
            # Start with the ZIP footer, then let remotezip request the directory and required members.
            with RemoteZip(
                url, session=session, timeout=HTTP_TIMEOUT, initial_buffer_size=ZIP_END_RECORD_SIZE
            ) as archive:
                extract_patient_files(archive, destinations, staging)
        except (RemoteZipError, BadZipFile, requests.RequestException, RangeReadError) as error:
            print(f"{patient.patient_id}: selective read failed ({error}). Using one temporary ZIP.", flush=True)
            # The OS releases this disk-backed ZIP when the process closes its handle.
            with TemporaryFile(dir=staging) as local_archive:
                # Windows wraps the binary stream and delegates its file methods.
                stream_download(session, url, cast(BinaryIO, local_archive))
                with ZipFile(local_archive) as archive:
                    extract_patient_files(archive, destinations, staging)
            method = "temporary ZIP"

        # Each member is fully extracted and CRC-checked before it reaches data/raw.
        destinations[0].parent.mkdir(parents=True, exist_ok=True)
        for path in destinations:
            (staging / path.name).replace(path)
    return method


def export_patient_split(
    config: DatasetConfig, patients: list[Patient], assignments: dict[str, int]
) -> None:
    """Publish reproducible CSVs using only identifiers, official groups, and file paths."""
    manifest_rows = (
        (
            patient.patient_id,
            patient.official_group,
            patient.split,
            *(path.relative_to(config.root).as_posix() for path in patient_files(config.raw_dir, patient.patient_id)),
        )
        for patient in patients
    )
    write_csv(
        config.patient_manifest,
        ("patient_id", "official_group", "split", *PATIENT_FILE_SUFFIXES),
        manifest_rows,
    )
    write_csv(
        config.fold_manifest,
        ("patient_id", "validation_fold"),
        ((patient.patient_id, assignments[patient.patient_id]) for patient in patients if patient.split == DEVELOPMENT),
    )


def import_patients(
    config: DatasetConfig, session: requests.Session, patients: list[Patient], probe: bool
) -> None:
    """Import the verified roster in order and name any patient that needs a rerun."""
    for patient in patients:
        try:
            method = import_patient(config, session, patient)
        except (ValueError, OSError, BadZipFile) as error:
            raise ValueError(f"{patient.patient_id}: incomplete import. {error}") from error
        if probe or method != "already present":
            print(f"{patient.patient_id}: {method}", flush=True)


def prepare_dataset(config: DatasetConfig, probe: bool) -> None:
    """Prepare the source data and export its verified groups once the import is complete."""
    with requests.Session() as session:
        # Verify the roster and define folds before touching patient archives.
        clinical_csv = config.raw_dir / config.clinical_csv
        if not clinical_csv.is_file() or clinical_csv.stat().st_size == 0:
            download_file(session, config.file_url(config.clinical_csv), clinical_csv)
        patients = read_patients(clinical_csv, config.patient_count)
        assignments = development_folds(patients, config.development_folds)

        # On a fresh import the numeric roster starts with the Patient 1 range check.
        import_patients(config, session, patients[:1] if probe else patients, probe)

    # Publish cohort and fold membership only for a complete import.
    if not probe:
        export_patient_split(config, patients, assignments)
        counts = {split: sum(p.split == split for p in patients) for split in (DEVELOPMENT, FINAL_TEST)}
        print(
            f"Verified {counts[DEVELOPMENT]} development and {counts[FINAL_TEST]} final-test patients "
            f"with {config.development_folds} development folds."
        )


def main(argv: list[str] | None = None) -> int:
    """Run the dataset preparation command and report failures on stderr."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG_PATH)
    parser.add_argument("--probe", action="store_true", help="Check whether Patient 1 can be imported or is already present.")
    args = parser.parse_args(argv)

    try:
        prepare_dataset(load_config(args.config), args.probe)
    except (KeyError, ValueError, OSError, yaml.YAMLError) as error:
        print(f"HyCervix import failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
