from pathlib import Path
import sys
import torch

sys.path.insert(0, str(Path(__file__).parents[1]))
from models.lstm_multitask import LSTMMultiTaskNet


def test_lstm_shapes_and_ranges():
    model = LSTMMultiTaskNet()
    model.eval()
    output = model(torch.randn(2, 168, 8))
    assert output["severity"].shape == (2,)
    assert output["risk_logits"].shape == (2, 4)
    assert output["velocity"].shape == (2,)
    assert torch.all((output["severity"] >= 0) & (output["severity"] <= 100))

