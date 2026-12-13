from pathlib import Path
import sys

import pytest
import torch

sys.path.insert(0, str(Path(__file__).parents[1]))
from models import MultiTaskNet


def test_multitask_shapes_and_ranges():
    model = MultiTaskNet(input_dim=8)
    model.eval()
    output = model(torch.randn(5, 8))
    assert output["severity"].shape == (5,)
    assert output["risk_logits"].shape == (5, 4)
    assert output["velocity"].shape == (5,)
    assert torch.all((output["severity"] >= 0) & (output["severity"] <= 100))


def test_invalid_feature_shape():
    model = MultiTaskNet(input_dim=8)
    with pytest.raises(ValueError, match="expected 8 features"):
        model(torch.randn(2, 7))

