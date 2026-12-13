"""Temporal 7-day LSTM multi-task model for Agrometrics."""
from __future__ import annotations

from typing import TypedDict

import torch
from torch import Tensor, nn


class LSTMMultiTaskOutput(TypedDict):
    severity: Tensor
    risk_logits: Tensor
    velocity: Tensor


class LSTMMultiTaskNet(nn.Module):
    """Consume 168 hourly observations and predict the current disease state."""

    def __init__(self, input_dim: int = 8, sequence_length: int = 168, risk_classes: int = 4, hidden_dim: int = 64) -> None:
        super().__init__()
        if input_dim < 1 or sequence_length < 1 or risk_classes != 4:
            raise ValueError("input_dim and sequence_length must be positive; risk_classes must equal four")
        self.input_dim, self.sequence_length, self.risk_classes = input_dim, sequence_length, risk_classes
        self.lstm = nn.LSTM(input_size=input_dim, hidden_size=hidden_dim, num_layers=2, batch_first=True, dropout=0.2)
        self.encoder = nn.Sequential(nn.Linear(hidden_dim, 32), nn.BatchNorm1d(32), nn.ReLU(), nn.Dropout(0.2))
        self.severity_head = nn.Sequential(nn.Linear(32, 1), nn.Sigmoid())
        self.risk_head = nn.Linear(32, risk_classes)
        self.velocity_head = nn.Linear(32, 1)

    def forward(self, sequence: Tensor) -> LSTMMultiTaskOutput:
        if sequence.ndim != 3:
            raise ValueError(f"sequence must be 3-D, received shape {tuple(sequence.shape)}")
        if sequence.shape[1:] != (self.sequence_length, self.input_dim):
            raise ValueError(f"expected shape (batch, {self.sequence_length}, {self.input_dim}), received {tuple(sequence.shape)}")
        encoded_sequence, _ = self.lstm(sequence)
        encoded = self.encoder(encoded_sequence[:, -1, :])
        return {"severity": self.severity_head(encoded).squeeze(-1) * 100.0,
                "risk_logits": self.risk_head(encoded), "velocity": self.velocity_head(encoded).squeeze(-1)}

