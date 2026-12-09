"""Derive binary supervision and evaluation masks from HyCervix annotations."""

from typing import Any

import numpy as np
from numpy.typing import NDArray

from src.utils import ELIGIBLE_NORMAL_LABELS, INVASIVE_CARCINOMA


def invasive_pixel_masks(
    annotation_map: NDArray[Any], mask_outliers: NDArray[Any]
) -> tuple[NDArray[np.bool_], NDArray[np.bool_]]:
    """Return the positive and eligible masks, preserving the source grades."""
    if annotation_map.ndim != 2 or annotation_map.shape != mask_outliers.shape:
        raise ValueError("The annotation map and outlier mask must have the same two-dimensional shape.")

    # Only explicitly eligible labels contribute, and nonzero outliers override any label.
    inliers = mask_outliers == 0
    positive = (annotation_map == INVASIVE_CARCINOMA) & inliers
    normal = np.isin(annotation_map, ELIGIBLE_NORMAL_LABELS) & inliers
    return positive, positive | normal
