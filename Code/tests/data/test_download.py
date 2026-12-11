import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZIP_STORED, ZipFile

import requests
import yaml
from urllib3.exceptions import ProtocolError

from src.data.download import main


class BrokenRangeBody(io.BytesIO):
    def read(self, size=-1):
        raise ProtocolError("Connection closed during a partial download")


class HyCervixImportTests(unittest.TestCase):
    def setUp(self):
        workspace = tempfile.TemporaryDirectory()
        self.addCleanup(workspace.cleanup)
        self.root = Path(workspace.name)
        self.config = self.root / "configs" / "config.yaml"
        self.config.parent.mkdir()
        config = yaml.safe_load(
            (Path(__file__).resolve().parents[2] / "configs" / "config.yaml").read_text()
        )
        config["dataset"]["patient_count"] = 3
        config["dataset"]["development_folds"] = 2
        self.raw = self.root / config["dataset"]["raw_dir"]
        self.config.write_text(yaml.safe_dump(config))
        self.csv = b"AnonID;Group\nPatient_3;Test\nPatient_2;Train\nPatient_1;Train\n"
        self.downloads = []
        self.ignore_range = False
        self.break_range_body = False
        self.missing_diagnosis = None

    def archive(self, patient_id):
        # Leave room between archive ends so a range read need not fetch the cube.
        archive = io.BytesIO()
        with ZipFile(archive, "w", compression=ZIP_STORED) as patient:
            patient.writestr(f"{patient_id}/cube.dat", b"0" * 200_000)
            patient.writestr(f"{patient_id}/{patient_id}_RGB.png", b"image")
            patient.writestr(f"{patient_id}/{patient_id}_GT.mat", b"ground truth")
            if patient_id != self.missing_diagnosis:
                patient.writestr(f"{patient_id}/{patient_id}_Diagnostic.txt", b"diagnosis")
        return archive.getvalue()

    def respond(self, method, url, **kwargs):
        # Simulate the publisher's HTTP interface, including byte range responses.
        filename = url.split("?", 1)[0].rsplit("/", 1)[-1]
        body = self.csv if filename.endswith(".csv") else self.archive(filename[:-4])
        byte_range = kwargs.get("headers", {}).get("Range")
        self.downloads.append((filename, byte_range))
        response = requests.Response()
        response.url = url
        response.status_code = 200
        if byte_range and not self.ignore_range:
            first, last = byte_range.removeprefix("bytes=").split("-")
            start = int(first) if first else len(body) - int(last)
            end = min(int(last), len(body) - 1) if first and last else len(body) - 1
            response.status_code = 206
            response.headers["Content-Range"] = f"bytes {start}-{end}/{len(body)}"
            body = body[start : end + 1]
        response.headers["Content-Length"] = str(len(body))
        response.raw = io.BytesIO(body)
        if self.break_range_body and byte_range and body.startswith(b"PK\x03\x04") and b"_RGB.png" in body[:128]:
            response.raw = BrokenRangeBody(body)
        return response

    def run_import(self, *args):
        with patch.object(requests.Session, "request", side_effect=self.respond):
            return main(["--config", str(self.config), *args])

    def test_selective_import_exports_reproducible_patient_split(self):
        self.assertEqual(self.run_import(), 0)
        self.assertEqual(self.downloads[1][0], "Patient_1.zip")
        archives = [(filename, span) for filename, span in self.downloads if filename.endswith(".zip")]
        self.assertTrue(archives)
        self.assertTrue(all(span for _, span in archives))
        raw = self.raw
        self.assertEqual(len(list(raw.glob("Patient_*/*"))), 9)
        self.assertFalse(list(raw.rglob("cube.*")))
        results = self.root / "results" / "data"
        manifest = (results / "patient_manifest.csv").read_bytes()
        folds = (results / "development_folds.csv").read_bytes()
        self.assertIn(b"Patient_3,Test,final_test", manifest)
        self.assertNotIn(b"Patient_3", folds)
        for patient_id in (b"Patient_1", b"Patient_2"):
            self.assertEqual(sum(patient_id in row for row in folds.splitlines()), 1)
        self.downloads.clear()
        self.assertEqual(self.run_import(), 0)
        self.assertEqual(self.downloads, [])
        self.assertEqual((results / "patient_manifest.csv").read_bytes(), manifest)
        self.assertEqual((results / "development_folds.csv").read_bytes(), folds)

    def test_probe_falls_back_to_one_temporary_archive_when_range_is_ignored(self):
        self.ignore_range = True
        self.assertEqual(self.run_import("--probe"), 0)
        full_archives = [filename for filename, span in self.downloads if filename.endswith(".zip") and not span]
        self.assertEqual(full_archives, ["Patient_1.zip"])
        data = self.root / "data"
        self.assertEqual(len(list((self.raw / "Patient_1").iterdir())), 3)
        self.assertEqual(list((data / "tmp").iterdir()), [])
        self.assertFalse((self.root / "results").exists())

    def test_probe_recovers_when_a_member_range_disconnects_during_read(self):
        self.break_range_body = True
        self.assertEqual(self.run_import("--probe"), 0)
        self.assertIn(("Patient_1.zip", None), self.downloads)
        data = self.root / "data"
        self.assertEqual((self.raw / "Patient_1" / "Patient_1_RGB.png").read_bytes(), b"image")
        self.assertEqual(list((data / "tmp").iterdir()), [])

    def test_rerun_keeps_completed_patients_when_an_archive_is_missing_a_member(self):
        self.missing_diagnosis = "Patient_2"
        self.assertEqual(self.run_import(), 1)
        raw = self.raw
        self.assertTrue((raw / "Patient_1" / "Patient_1_Diagnostic.txt").is_file())
        self.assertFalse((raw / "Patient_2").exists())
        self.assertFalse((self.root / "results").exists())

        self.missing_diagnosis = None
        self.downloads.clear()
        self.assertEqual(self.run_import(), 0)
        self.assertNotIn("Patient_1.zip", [filename for filename, _ in self.downloads])
        self.assertTrue((raw / "Patient_2" / "Patient_2_Diagnostic.txt").is_file())

    def test_duplicate_patient_is_rejected_before_archive_requests(self):
        self.csv = b"AnonID;Group\nPatient_1;Train\nPatient_1;Test\nPatient_3;Test\n"
        self.assertEqual(self.run_import(), 1)
        self.assertEqual(self.downloads, [("anonymizedClinicalData.csv", None)])
        self.assertFalse((self.root / "results").exists())
