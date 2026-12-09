import unittest

import numpy as np

from src.data.labels import invasive_pixel_masks


class InvasivePixelMasksTests(unittest.TestCase):
    def test_only_eligible_non_outlier_pixels_contribute(self) -> None:
        labels = np.array([[0, 100, 101, 102, 103, 104, 105], [200, 201, 202, 300, 300, 103, 999]])
        original = labels.copy()
        outliers = np.zeros_like(labels, dtype=bool)
        outliers[1, 4:6] = True

        positive, eligible = invasive_pixel_masks(labels, outliers)

        np.testing.assert_array_equal(positive, [
            [False, False, False, False, False, False, False],
            [False, False, False, True, False, False, False],
        ])
        np.testing.assert_array_equal(eligible, [
            [False, False, False, False, True, True, False],
            [False, False, False, True, False, False, False],
        ])
        np.testing.assert_array_equal(labels, original)

    def test_rejects_misaligned_masks(self) -> None:
        with self.assertRaisesRegex(ValueError, "same two-dimensional shape"):
            invasive_pixel_masks(np.zeros((2, 3)), np.zeros((1, 3)))
