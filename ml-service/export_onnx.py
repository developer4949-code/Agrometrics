"""Export the trained model to ONNX and apply dynamic INT8 quantization."""
from __future__ import annotations

from pathlib import Path
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

import torch
from onnxruntime.quantization import QuantType, quantize_dynamic

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import MultiTaskNet

WEIGHTS = Path(__file__).resolve().parent / "weights"


class ExportWrapper(torch.nn.Module):
    def __init__(self, model: MultiTaskNet) -> None:
        super().__init__()
        self.model = model

    def forward(self, features: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        output = self.model(features)
        return output["severity"], output["risk_logits"], output["velocity"]


def export() -> tuple[Path, Path]:
    checkpoint = torch.load(WEIGHTS / "agrometrics_multitask.pt", map_location="cpu", weights_only=False)
    model = MultiTaskNet(input_dim=checkpoint["input_dim"]); model.load_state_dict(checkpoint["model"]); model.eval()
    fp32_path, int8_path = WEIGHTS / "agrometrics_multitask.onnx", WEIGHTS / "agrometrics_quantized.onnx"
    torch.onnx.export(ExportWrapper(model).eval(), torch.zeros(1, checkpoint["input_dim"]), str(fp32_path), input_names=["features"], output_names=["severity", "risk_logits", "velocity"], dynamic_axes={"features": {0: "batch"}, "severity": {0: "batch"}, "risk_logits": {0: "batch"}, "velocity": {0: "batch"}}, opset_version=17, dynamo=False)
    quantize_dynamic(str(fp32_path), str(int8_path), weight_type=QuantType.QInt8)
    return fp32_path, int8_path


if __name__ == "__main__":
    fp32, int8 = export(); print(f"Exported {fp32} and {int8}")

