import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from scipy.io import savemat

from src.data.eda import development_rows, inspect_patient, verified_patients
from src.data.download import DatasetConfig, patient_file


class DevelopmentCohortTests(unittest.TestCase):
    def test_matching_manifests_cannot_override_the_official_holdout(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            manifest, folds = root / "manifest.csv", root / "folds.csv"
            (root / "clinical.csv").write_text("AnonID;Group\nPatient_1;Train\nPatient_2;Test\n")
            manifest.write_text("patient_id,official_group,split\nPatient_2,Train,development\n")
            folds.write_text("patient_id,validation_fold\nPatient_2,1\n")
            config = DatasetConfig(root, "", "clinical.csv", 2, root, root, manifest, folds, 2)
            with self.assertRaisesRegex(ValueError, "official clinical CSV"):
                verified_patients(config)

    def test_only_verified_development_patients_are_returned(self):
        development = dict(patient_id="Patient_1", official_group="Train", split="development")
        holdout = dict(patient_id="Patient_2", official_group="Test", split="final_test")
        rows = [holdout, development]
        self.assertEqual(development_rows(rows, ["Patient_1"]), [development])
        for patients, folds in [(rows * 2, ["Patient_1"]), (rows, ["Patient_2"]),
                                (rows, ["Patient_1"] * 2)]:
            with self.assertRaises(ValueError):
                development_rows(patients, folds)


class MeasurementTests(unittest.TestCase):
    def test_outliers_empty_regions_and_incomplete_inputs(self):
        with TemporaryDirectory() as folder:
            raw = Path(folder)
            patient = "Patient_1"
            rgb = patient_file(raw, patient, "rgb_path")
            rgb.parent.mkdir()
            Image.new("RGB", (3, 2)).save(rgb)
            gt = patient_file(raw, patient, "ground_truth_path")
            labels = np.array([[300, 300, 0], [103, 201, 104]])
            outliers = np.array([[0, 1, 0], [0, 0, 0]])
            savemat(gt, dict(annotation_map=labels, mask_outliers=outliers))
            summary, counts, regions = inspect_patient(raw, patient)
            self.assertIn("Error", summary["diagnosis_status"])
            self.assertEqual((summary["eligible"], summary["labelled"], summary["outliers"]), (3, 5, 1))
            self.assertEqual(counts[300], 2)
            self.assertEqual([r["area_px"] for r in regions], [1])
            savemat(gt, dict(annotation_map=labels * 0, mask_outliers=outliers))
            self.assertEqual(inspect_patient(raw, patient)[0]["regions"], 0)
            Image.new("RGB", (2, 3)).save(rgb)
            self.assertIsNone(inspect_patient(raw, patient)[0]["regions"])
            gt.write_bytes(b"bad MAT")
            self.assertIn("Error", inspect_patient(raw, patient)[0]["annotation_status"])
