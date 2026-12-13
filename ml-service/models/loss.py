"""Homoscedastic uncertainty weighting for the three Agrometrics tasks."""
from __future__ import annotations

from typing import Mapping

import torch
from torch import Tensor, nn
from torch.nn import functional as F


class HomoscedasticMultiTaskLoss(nn.Module):
    """Learn task weights using one log variance per objective.

    The objective is ``exp(-s_i) * L_i + s_i`` for each task, where ``s_i`` is
    the learnable log variance. This keeps the weighting positive and lets the
    model adapt to the different scales of severity, risk, and velocity losses.
    """

    def __init__(self, initial_log_variance: float = 0.0) -> None:
        super().__init__()
        initial = torch.full((3,), float(initial_log_variance), dtype=torch.float32)
        self.log_variances = nn.Parameter(initial)

    def forward(self, predictions: Mapping[str, Tensor], targets: Mapping[str, Tensor]) -> dict[str, Tensor]:
        required = {"severity", "risk_logits", "velocity"}
        if set(predictions) != required:
            raise ValueError(f"predictions must contain exactly {sorted(required)}")
        if set(targets) != {"severity", "risk", "velocity"}:
            raise ValueError("targets must contain severity, risk, and velocity")
        losses = torch.stack((
            F.mse_loss(predictions["severity"], targets["severity"]),
            F.cross_entropy(predictions["risk_logits"], targets["risk"].long()),
            F.smooth_l1_loss(predictions["velocity"], targets["velocity"]),
        ))
        weighted = torch.exp(-self.log_variances) * losses + self.log_variances
        return {"total": weighted.sum(), "severity": losses[0], "risk": losses[1], "velocity": losses[2]}

