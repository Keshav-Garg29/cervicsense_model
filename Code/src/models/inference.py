"""Restore Model 1 with its recorded preprocessing and display threshold."""

from pathlib import Path

import numpy as np
import torch

from src.data.preprocessing import RGBTransform
from src.models.model1 import Model1


class Predictor:
    def __init__(self, checkpoint: Path):
        artifact = torch.load(checkpoint, map_location="cpu", weights_only=True)
        self.model = Model1()
        self.model.load_state_dict(artifact["weights"])
        self.model.eval()
        settings = artifact["report"]["preprocessing"]
        self.transform = RGBTransform(settings["size"], np.array(settings["mean"], np.float32),
                                      np.array(settings["std"], np.float32))
        self.threshold = artifact["report"]["settings"]["display_threshold"]

    @torch.inference_mode()
    def scores(self, image: np.ndarray) -> np.ndarray:
        return self.model(torch.from_numpy(image)[None])[0].sigmoid().numpy()
