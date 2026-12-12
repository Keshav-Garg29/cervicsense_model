"""Whole-photo RGB preprocessing shared by Model 1 training and inference."""

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import yaml
from PIL import Image

from src.data.augmentation import TrainingView
from src.utils import DEFAULT_CONFIG_PATH


@dataclass(frozen=True)
class ResizeGeometry:
    original: tuple[int, int]  # Pillow order: width, height.
    size: int
    width: int
    height: int

    @property
    def left(self) -> int:
        return (self.size - self.width) // 2

    @property
    def top(self) -> int:
        return (self.size - self.height) // 2

    @property
    def content(self) -> tuple[slice, slice]:
        return slice(self.top, self.top + self.height), slice(self.left, self.left + self.width)

    def mask(self, mask: np.ndarray) -> np.ndarray:
        """Resize a discrete source grid without mixing labels."""
        if mask.shape != self.original[::-1]:
            raise ValueError("Mask dimensions differ from the RGB photo.")
        resized = Image.fromarray(mask).resize((self.width, self.height), Image.Resampling.NEAREST)
        result = np.zeros((self.size, self.size), dtype=mask.dtype)
        result[self.content] = np.asarray(resized)
        return result

    def restore(self, scores: np.ndarray) -> np.ndarray:
        """Remove padding before interpolating continuous scores onto the source grid."""
        if scores.shape != (self.size, self.size):
            raise ValueError("Expected a score map on the model input grid.")
        content = Image.fromarray(scores[self.content].astype(np.float32))
        return np.asarray(content.resize(self.original, Image.Resampling.BILINEAR))


@dataclass(frozen=True)
class PreparedTrainingView:
    patient_id: str
    rotation_degrees: int
    tensor: np.ndarray  # Normalized float32, channels first.
    positive: np.ndarray
    eligible: np.ndarray


@dataclass(frozen=True)
class RGBTransform:
    size: int
    mean: np.ndarray
    std: np.ndarray

    @classmethod
    def from_config(cls, path: Path = DEFAULT_CONFIG_PATH) -> "RGBTransform":
        settings = yaml.safe_load(path.read_text(encoding="utf-8"))["preprocessing"]
        return cls.from_settings(settings)

    @classmethod
    def from_settings(cls, settings: dict) -> "RGBTransform":
        return cls(settings["size"], np.array(settings["mean"], np.float32),
                   np.array(settings["std"], np.float32))

    def geometry(self, width: int, height: int) -> ResizeGeometry:
        scale = self.size / max(width, height)
        return ResizeGeometry((width, height), self.size, max(1, round(scale * width)),
                              max(1, round(scale * height)))

    def image(self, rgb: np.ndarray) -> tuple[np.ndarray, ResizeGeometry]:
        """Return float32 channels-first RGB and the exact resize geometry."""
        if rgb.dtype != np.uint8 or rgb.ndim != 3 or rgb.shape[2] != 3 or not rgb.size:
            raise ValueError("Expected a nonempty uint8 RGB photo.")
        geometry = self.geometry(rgb.shape[1], rgb.shape[0])
        resized = Image.fromarray(rgb).resize((geometry.width, geometry.height), Image.Resampling.BILINEAR)
        normalized = (np.asarray(resized, np.float32) / 255 - self.mean) / self.std

        # Zero in normalized space corresponds to the encoder's channel mean.
        result = np.zeros((3, self.size, self.size), dtype=np.float32)
        rows, cols = geometry.content
        result[:, rows, cols] = normalized.transpose(2, 0, 1)
        return result, geometry

    def training_view(self, view: TrainingView) -> PreparedTrainingView:
        if view.rgb.shape[:2] != view.positive.shape or view.positive.shape != view.eligible.shape:
            raise ValueError("Training mask dimensions differ from the RGB photo.")
        image, geometry = self.image(view.rgb)
        return PreparedTrainingView(view.patient_id, view.rotation_degrees, image,
                                    geometry.mask(view.positive), geometry.mask(view.eligible))
