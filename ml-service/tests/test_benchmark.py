from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).parents[1]))
from benchmark import benchmark


def test_benchmark_outputs_all_models():
    result = benchmark()
    assert set(result["metrics"]) == {"decision_tree", "random_forest", "xgboost", "pytorch_multitask"}
    for values in result["metrics"].values():
        assert set(values) == {"severity_mae", "risk_macro_f1", "velocity_r2", "inference_latency_ms"}
        assert values["inference_latency_ms"] >= 0
    saved = Path(__file__).parents[1] / "weights" / "benchmark_results.json"
    assert json.loads(saved.read_text(encoding="utf-8"))["dataset"]["test_rows"] > 0

