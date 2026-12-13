from pathlib import Path
import sys

import torch

sys.path.insert(0, str(Path(__file__).parents[1]))
from models import MultiTaskNet
from models.loss import HomoscedasticMultiTaskLoss


def test_uncertainty_loss_is_differentiable():
    model = MultiTaskNet().train()
    criterion = HomoscedasticMultiTaskLoss()
    predictions = model(torch.randn(6, 8))
    targets = {"severity": torch.rand(6) * 100, "risk": torch.tensor([0, 1, 2, 3, 0, 1]), "velocity": torch.randn(6)}
    result = criterion(predictions, targets)
    result["total"].backward()
    assert result["total"].isfinite()
    assert criterion.log_variances.grad is not None

