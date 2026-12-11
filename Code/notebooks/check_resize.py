"""Export component counts at the configured input size on verified development patients."""

import csv

import numpy as np
from scipy import ndimage

from src.data.augmentation import training_views
from src.data.preprocessing import RGBTransform
from src.utils import EDA_RESULTS


def main() -> None:
    transform = RGBTransform.from_config()
    rows = []
    for view in training_views(validation_fold=None):
        if view.rotation_degrees or not view.positive.any():
            continue
        # Keep a distinct ID for each original eight-connected marking during resize.
        components, count = ndimage.label(view.positive, structure=np.ones((3, 3)))
        height, width = components.shape
        resized = transform.geometry(width, height).mask(components)
        for component in range(1, count + 1):
            rows.append((view.patient_id, component, transform.size,
                         np.count_nonzero(components == component), np.count_nonzero(resized == component)))

    EDA_RESULTS.mkdir(parents=True, exist_ok=True)
    with (EDA_RESULTS / "resize_components.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("patient_id", "component", "input_size", "source_pixels", "resized_pixels"))
        writer.writerows(rows)
    if not rows or any(row[-1] == 0 for row in rows):
        raise ValueError("Missing development markings after resize. Review resize_components.csv.")
    print(f"All {len(rows)} markings survived. Smallest resized marking: {min(r[-1] for r in rows)} pixels.")


if __name__ == "__main__":
    main()
