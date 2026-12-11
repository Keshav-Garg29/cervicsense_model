"""Shared Cervisense configuration path and HyCervix label IDs."""

from pathlib import Path

DEFAULT_CONFIG_PATH = Path("configs/config.yaml")
INVASIVE_CARCINOMA = 300
UNLABELLED = 0
EDA_RESULTS = Path("results/eda")
ELIGIBLE_NORMAL_LABELS = (103, 104)
