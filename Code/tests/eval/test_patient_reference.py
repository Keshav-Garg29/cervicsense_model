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
                    path = root / f"{patient_id}_Diagnostic.txt"
                    if diagnosis is not None:
                        path.write_text(f" {diagnosis.lower()}\n", encoding="utf-8-sig")
                    clinical.writerow([patient_id, "Train", *fields])
                    split.writerow([patient_id, "Train", "development", path.name])
                # A development audit must never resolve this holdout diagnosis path.
                clinical.writerow(["Patient_99", "Test", "Healthy", "No", "HPV Negative", "Normal"])
                split.writerow(["Patient_99", "Test", "final_test", "../outside.txt"])

            references = read_patient_references(clinical_csv, manifest, root, split=DEVELOPMENT)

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
