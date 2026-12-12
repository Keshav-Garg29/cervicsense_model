"""Model 1: ImageNet SqueezeNet encoder with a U-Net skip decoder."""

import torch
from torch import nn
from torch.nn import functional as F
from torchvision.models import SqueezeNet1_1_Weights, squeezenet1_1


class Model1(nn.Module):
    def __init__(self, *, pretrained: bool = False):
        super().__init__()
        weights = SqueezeNet1_1_Weights.IMAGENET1K_V1 if pretrained else None
        features = squeezenet1_1(weights=weights).features
        self.stages = nn.ModuleList([features[:2], features[2:5], features[5:8], features[8:]])
        self.stages.requires_grad_(False)
        self.bridge = nn.Conv2d(512, 32, 1)
        self.blocks = nn.ModuleList([
            nn.Sequential(nn.Conv2d(inputs, outputs, 3, padding=1), nn.ReLU())
            for inputs, outputs in [(32 + 256, 24), (24 + 128, 16), (16 + 64, 8)]
        ])
        self.head = nn.Conv2d(8, 1, 1)

    def forward(self, image: torch.Tensor) -> torch.Tensor:
        # Decode each encoder scale with its corresponding spatial skip.
        skips = []
        features = image
        for stage in self.stages:
            features = stage(features)
            skips.append(features)
        decoded = self.bridge(skips.pop())
        for block, skip in zip(self.blocks, reversed(skips)):
            decoded = F.interpolate(decoded, size=skip.shape[-2:], mode="bilinear", align_corners=False)
            decoded = block(torch.cat([decoded, skip], dim=1))
        logits = F.interpolate(self.head(decoded), size=image.shape[-2:], mode="bilinear", align_corners=False)
        return logits[:, 0]
