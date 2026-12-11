import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from PIL import Image
from scipy.io import savemat
import yaml

from src.data.augmentation import training_views
from src.data.download import load_config, patient_file
from src.utils import DEFAULT_CONFIG_PATH, ELIGIBLE_NORMAL_LABELS, INVASIVE_CARCINOMA


class TrainingAugmentationTests(unittest.TestCase):
    def test_rotates_training_photo_and_masks_without_opening_held_out_photos(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / DEFAULT_CONFIG_PATH
            settings = yaml.safe_load(DEFAULT_CONFIG_PATH.read_text())
            settings["dataset"].update(patient_count=4, development_folds=2)
            path.parent.mkdir()
            path.write_text(yaml.safe_dump(settings))
            config = load_config(path)
            config.raw_dir.mkdir(parents=True)
            config.patient_manifest.parent.mkdir(parents=True)

            # Leave both held-out patients' image and annotation files absent.
            patients = ["Patient_1", "Patient_2", "Patient_3", "Patient_4"]
            manifest = ["patient_id,official_group,split,rgb_path,ground_truth_path,diagnosis_path"]
            for i, patient in enumerate(patients):
                paths = [patient_file(config.raw_dir, patient, kind).relative_to(root).as_posix()
                         for kind in ("rgb_path", "ground_truth_path", "diagnosis_path")]
                group = "Test,final_test" if i == 3 else "Train,development"
                manifest.append(",".join([patient, group, *paths]))
            config.patient_manifest.write_text("\n".join(manifest))
            config.fold_manifest.write_text("patient_id,validation_fold\nPatient_1,1\nPatient_2,2\nPatient_3,1\n")
            (config.raw_dir / config.clinical_csv).write_text(
                "AnonID;Group\nPatient_1;Train\nPatient_2;Train\nPatient_3;Train\nPatient_4;Test\n")

            labels = np.array([[INVASIVE_CARCINOMA, ELIGIBLE_NORMAL_LABELS[0], INVASIVE_CARCINOMA],
                               [0, 0, 0]])
            outliers = np.array([[0, 0, 1], [0, 0, 0]])
            photo = np.zeros((2, 3, 3), dtype=np.uint8)
            photo[0, :, 0] = [1, 2, 3]
            for patient, annotation in [("Patient_1", labels), ("Patient_3", labels * 0)]:
                gt = patient_file(config.raw_dir, patient, "ground_truth_path")
                gt.parent.mkdir()
                savemat(gt, dict(annotation_map=annotation, mask_outliers=outliers))
            Image.fromarray(photo).save(patient_file(config.raw_dir, "Patient_1", "rgb_path"))
            views = list(training_views(validation_fold=2, config_path=path))
            self.assertEqual([v.rotation_degrees for v in views], [0, 90, 180, 270])
            for view in views:
                self.assertEqual(view.patient_id, "Patient_1")
                red = view.rgb[:, :, 0]
                np.testing.assert_array_equal(view.positive, red == 1)
                np.testing.assert_array_equal(view.eligible, (red == 1) | (red == 2))
            np.testing.assert_array_equal(views[1].rgb[:, :, 0], [[3, 0], [2, 0], [1, 0]])
