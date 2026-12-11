# What the HyCervix development photos show

Of the 63 original development photos, **23 contain pixels that Cervisense can use for training**. Only **four patients** contribute invasive-cancer markings. This exploratory data analysis describes the source photos and annotations before augmentation or model training. The official split reserves another 14 patients for final testing.

## Which labels appear?

The upper bars count patients whose photos contain each label. The lower bars count pixels before unreliable pixels are removed. Label `0` means unlabelled, `103` and `104` mark eligible normal tissue, and `300` marks invasive carcinoma. The four patients with label `300` contribute 22,298 originally marked pixels.

![Patient counts and pixel counts by original annotation label](labels.png)

## How much of each photo can be used?

Across all photos, 35.0% of pixels carry a label and 10.7% qualify under the training rules. The dataset flags 0.7% as unreliable. These percentages overlap. The orange dots along the zero line represent the 40 photos with no eligible pixels. Each colour is sorted independently, so dots at the same horizontal position can represent different patients.

![Percentage of each photo covered by labelled, eligible and unreliable pixels](coverage.png)

## How large are the invasive markings?

The left panel shows one dot for each connected patch of eligible invasive pixels. The 16 patches range from **166 to 5,505 pixels**, with a median of 1,078.5. Separate patches can belong to the same lesion. The right panel places each patch's centre on an image-sized coordinate grid. Centres span 19%–61% of the width from the left and 27%–60% of the height from the top. With only four contributing patients, preprocessing should preserve the whole photo and check that the smallest patches survive resizing.

![Size and centre of each invasive marking, grouped by patient](regions.png)

## How much does lighting vary?

The photos are ordered from darkest to brightest by whole-image average. Mean brightness ranges from **119.9 to 129.3** on a 0–255 scale. The three examples show the darkest, middle and brightest photos by that measure. These synthetic RGB images provide a reference for choosing training transformations. Lighting on the intended camera still requires separate evaluation.

![Mean red, green, blue and brightness values with three example photos](lighting.png)

## Do the markings line up with the photos?

All 63 photos and their annotation maps measured **801 × 801 pixels**, and all 63 diagnosis files were readable. Visual review of the six alignment sheets found no obvious whole-image shift or flip at sheet resolution. Yellow outlines mark source-label boundaries, magenta marks unreliable areas, and cyan marks eligible invasive regions. This check can reveal a misplaced overlay. Clinical accuracy and pixel-level registration require separate verification.

## Reproduce the analysis

### Model 1 preprocessing

Use the whole photo, resized with bilinear interpolation to fit a 512 × 512 grid, then center-pad. At this size all 16 development markings retain eligible invasive pixels. The smallest marking goes from 166 pixels to 69. Run `python -m notebooks.check_resize` to reproduce the per-marking counts in `results/eda/resize_components.csv`.

The shared transform scales RGB to [0, 1] and applies the fixed ImageNet channel mean and standard deviation in configuration. Choose pretrained weights that expect this normalization. A zero in normalized padding corresponds to the encoder mean. Supervision uses nearest-neighbour resampling and excludes padding. Training uses the configured paired quarter turns. The narrow brightness range in these synthetic photos supplies limited evidence for colour augmentation, so validation and inference use only the deterministic image transform and training adds rotations only.

Launch the controlled browser demo with `python -m src.demo_server` from the project directory in `vk26`. Open `http://127.0.0.1:8000` to exercise the shared transform and original-photo box placement.

### Development EDA exports

With the HyCervix data and verified split prepared, activate `vk26` and run `jupyter execute notebooks/development_eda.ipynb` from the project directory. It writes the charts, all six alignment sheets, the patient inventory and numerical tables to `results/eda/`. [Development notebook](../../notebooks/development_eda.ipynb)

Figures are derived from *HyCervix* v1 by Carlos Vega, Norberto Medina, Raquel Leon, Himar Fabelo, Alicia Martín and Gustavo M. Callico. Cervisense computed the summaries and selected the example photos. [Dataset record](https://doi.org/10.5281/zenodo.18208664) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
