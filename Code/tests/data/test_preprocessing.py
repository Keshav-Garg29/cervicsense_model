import unittest

import numpy as np

from src.data.augmentation import TrainingView
from src.data.preprocessing import RGBTransform


class PreprocessingTests(unittest.TestCase):
    def test_training_and_inference_share_normalized_rgb(self):
        transform = RGBTransform.from_config()
        for height, width in [(11, 11), (9, 17), (17, 9)]:
            with self.subTest(shape=(height, width)):
                rgb = np.full((height, width, 3), [255, 0, 0], np.uint8)
                mask = np.ones((height, width), bool)
                view = TrainingView("fixture", 0, rgb, mask, mask)
                train = transform.training_view(view)
                image, geometry = transform.image(rgb)
                np.testing.assert_array_equal(image, train.tensor)
                np.testing.assert_allclose(image[:, 256, 256], [2.24891, -2.03571, -1.80444], atol=1e-5)
                np.testing.assert_array_equal(train.eligible, train.positive)
                self.assertEqual(train.eligible.sum(), geometry.width * geometry.height)
                np.testing.assert_array_equal(geometry.restore(train.positive), mask)

    def test_labels_and_source_coordinates_survive_odd_padding(self):
        transform = RGBTransform.from_config()
        for height, width in [(13, 13), (13, 19), (19, 13)]:
            geometry = transform.geometry(width, height)
            grades = np.zeros((height, width), np.int32)
            grades[1:4, 2:6] = 300
            grades[-3:, -4:] = 104
            resized = geometry.mask(grades)
            self.assertEqual(set(np.unique(resized)), {0, 104, 300})
            for grade in (104, 300):
                np.testing.assert_array_equal(geometry.restore(resized == grade) >= 0.5, grades == grade)

    def test_rejects_misaligned_supervision(self):
        rgb = np.zeros((5, 7, 3), np.uint8)
        mask = np.ones((5, 7), bool)
        with self.assertRaisesRegex(ValueError, "dimensions"):
            RGBTransform.from_config().training_view(TrainingView("fixture", 0, rgb, mask.T, mask))

    def test_downsampled_rgb_landmark_lines_up_with_its_mask(self):
        transform = RGBTransform.from_config()
        for height, width in [(505, 801), (801, 505)]:
            rgb = np.zeros((height, width, 3), np.uint8)
            rgb[67:150, 155:238, 0] = 255
            marking = rgb[:, :, 0] == 255
            train = transform.training_view(TrainingView("fixture", 0, rgb, marking, marking))
            _, geometry = transform.image(rgb)
            self.assertEqual(transform.size - min(geometry.width, geometry.height), 189)

            # Recover the red channel and compare both grids at the landmark edges.
            red = train.tensor[0] * transform.std[0] + transform.mean[0]
            np.testing.assert_array_equal(red > 0.5, train.positive)
            restored = geometry.restore(red) > 0.5
            ys, xs = np.nonzero(restored)
            np.testing.assert_allclose([ys.min(), ys.max(), xs.min(), xs.max()],
                                       [67, 149, 155, 237], atol=1)
