"""Shared-encoder multi-task network for Agrometrics telemetry."""
from __future__ import annotations

from typing import TypedDict

import torch
from torch import Tensor, nn


class MultiTaskOutput(TypedDict):
    """Typed model output consumed by training and inference code."""

    severity: Tensor
    risk_logits: Tensor
    velocity: Tensor


class MultiTaskNet(nn.Module):
    """Predict severity, ordinal risk logits, and severity progression velocity.

    The shared encoder follows the project blueprint: ``d -> 128 -> 64 -> 32``
    with batch normalization, ReLU activations, and dropout. Severity is bounded
    to [0, 100] through a sigmoid head; risk remains as logits for CrossEntropyLoss.
    """

    def __init__(self, input_dim: int = 8, risk_classes: int = 4) -> None:
        super().__init__()
        if input_dim < 1:
            raise ValueError("input_dim must be positive")
        if risk_classes != 4:
            raise ValueError("Agrometrics risk rating requires exactly four classes")
        self.input_dim = input_dim
        self.risk_classes = risk_classes
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 128),
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(0.30),
            nn.Linear(128, 64),
            nn.BatchNorm1d(64),
            nn.ReLU(),
            nn.Dropout(0.20),
            nn.Linear(64, 32),
            nn.BatchNorm1d(32),
            nn.ReLU(),
        )
        self.severity_head = nn.Sequential(nn.Linear(32, 1), nn.Sigmoid())
        self.risk_head = nn.Linear(32, risk_classes)
        self.velocity_head = nn.Linear(32, 1)

    def forward(self, features: Tensor) -> MultiTaskOutput:
        """Return predictions for a batch shaped ``(batch, input_dim)``."""
        if features.ndim != 2:
            raise ValueError(f"features must be 2-D, received shape {tuple(features.shape)}")
        if features.shape[1] != self.input_dim:
            raise ValueError(f"expected {self.input_dim} features, received {features.shape[1]}")
        encoded = self.encoder(features)
        return {
            "severity": self.severity_head(encoded).squeeze(-1) * 100.0,
            "risk_logits": self.risk_head(encoded),
            "velocity": self.velocity_head(encoded).squeeze(-1),
        }


def build_model(input_dim: int = 8) -> MultiTaskNet:
    """Construct the canonical Agrometrics model."""
    return MultiTaskNet(input_dim=input_dim, risk_classes=4)

