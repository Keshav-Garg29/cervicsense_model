import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from src.data.splits import DEVELOPMENT
from src.eval.patient_reference import read_patient_references, summarize_patient_references


class PatientReferenceTests(unittest.TestCase):
    def test_development_audit_cross_checks_reference_and_reports_exclusions(self) -> None:
        cases = [
            ("Invasive Carcinoma", "Invasive Carcinoma", "Invasive Carcinoma", "HPV 16", "Minor change"),
            ("Healthy", "Healthy", "No", "HPV Negative", "Normal"),
            ("CIN 2", "CIN 2", "CIN 2", "HPV 16", "Major change"),
            ("CIN 3", "CIN 3", "CIN 3", "HPV 16", "Major change"),
            ("Invasive Carcinoma", "Invasive Carcinoma", "CIN 3", "HPV 16", "Invasive Carcinoma"),
            ("Invasive Carcinoma", "Invasive Carcinoma", "No", "HPV 16", "Invasive Carcinoma"),
            ("Healthy", "Invasive Carcinoma", "Invasive Carcinoma", "HPV Negative", "Normal"),
            ("Healthy", "Healthy", "CIN 2", "HPV Negative", "Normal"),
            ("Healthy", "Healthy", "No", "NA", "Normal"),
            ("Healthy", "Healthy", "No", "HPV Other", "Normal"),
            ("CIN 1", "CIN 1", "No", "HPV Other", "Normal"),
            ("HPV Infection", "HPV Infection", "No", "HPV Other", "Normal"),
            ("Unknown", "Unknown", "No", "HPV Other", "Normal"),
            (None, "Healthy", "No", "HPV Negative", "Normal"),
        ]
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            clinical_csv = root / "clinical.csv"
            manifest = root / "manifest.csv"
            with (
                clinical_csv.open("w", encoding="utf-8", newline="") as clinical_stream,
                manifest.open("w", encoding="utf-8", newline="") as manifest_stream,
            ):
                clinical = csv.writer(clinical_stream, delimiter=";")
                split = csv.writer(manifest_stream)
                clinical.writerow([
                    "AnonID", "Group", "DefinitiveDiagnostic", "BiopsyResult", "HPVTest", "ColposcopyResult",
                ])
                split.writerow(["patient_id", "official_group", "split", "diagnosis_path"])
                for number, (diagnosis, *fields) in enumerate(cases, start=1):
                    patient_id = f"Patient_{number}"
                    path = root / patient_id / f"{patient_id}_Diagnostic.txt"
                    if diagnosis is not None:
                        path.parent.mkdir()
                        path.write_text(f" {diagnosis.lower()}\n", encoding="utf-8-sig")
                    clinical.writerow([patient_id, "Train", *fields])
                    split.writerow([patient_id, "Train", "development", path.relative_to(root).as_posix()])
                # A development audit must never resolve this holdout diagnosis path.
                clinical.writerow(["Patient_15", "Test", "Healthy", "No", "HPV Negative", "Normal"])
                split.writerow(["Patient_15", "Test", "final_test", "../outside.txt"])

            references = read_patient_references(
                clinical_csv, manifest, root, raw_dir=root, patient_count=15, split=DEVELOPMENT,
            )

            # Removing a development patient must fail instead of changing the benchmark denominator.
            lines = manifest.read_text(encoding="utf-8").splitlines()
            manifest.write_text("\n".join([lines[0], *lines[2:]]) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "manifest membership.*missing: Patient_1"):
                read_patient_references(
                    clinical_csv, manifest, root, raw_dir=root, patient_count=15, split=DEVELOPMENT,
                )

        self.assertEqual([row.label for row in references], [1, 0] + [None] * 12)
        self.assertEqual([row.diagnosis for row in references[2:4]], ["CIN 2", "CIN 3"])
        self.assertEqual(summarize_patient_references(references), {
            "eligible_positive": 1,
            "eligible_negative": 1,
            "excluded": {
                "biopsy_disagreement": 2,
                "biopsy_unverified": 1,
                "diagnosis_disagreement": 1,
                "diagnosis_file_unavailable": 1,
                "diagnosis_unrecognized": 1,
                "normal_reference_unverified": 2,
                "outside_primary_comparison": 4,
            },
        })

    def test_development_manifest_cannot_redirect_to_a_holdout_diagnosis(self) -> None:
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            clinical = root / "clinical.csv"
            clinical.write_text(
                "AnonID;Group;DefinitiveDiagnostic;BiopsyResult;HPVTest;ColposcopyResult\n"
                "Patient_1;Train;Invasive Carcinoma;Invasive Carcinoma;HPV 16;Minor change\n"
                "Patient_2;Test;Invasive Carcinoma;Invasive Carcinoma;HPV 16;Minor change\n",
                encoding="utf-8",
            )
            manifest = root / "manifest.csv"
            manifest.write_text(
                "patient_id,official_group,split,diagnosis_path\n"
                "Patient_1,Train,development,Patient_2/Patient_2_Diagnostic.txt\n"
                "Patient_2,Test,final_test,Patient_2/Patient_2_Diagnostic.txt\n",
                encoding="utf-8",
            )
            holdout_file = root / "Patient_2" / "Patient_2_Diagnostic.txt"
            holdout_file.parent.mkdir()
            holdout_file.write_text("Invasive Carcinoma", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "Patient_1: diagnosis path"):
                read_patient_references(clinical, manifest, root, raw_dir=root, patient_count=2, split=DEVELOPMENT)
