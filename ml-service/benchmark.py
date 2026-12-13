"""Offline benchmark for the Agrometrics multi-task model and classical baselines."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import f1_score, mean_absolute_error, r2_score
from sklearn.multioutput import MultiOutputRegressor
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor
from xgboost import XGBClassifier, XGBRegressor

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import MultiTaskNet

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data-pipeline" / "processed"
WEIGHTS = Path(__file__).resolve().parent / "weights"
FEATURES = ["temperature_c", "relative_humidity_pct", "soil_moisture_pct", "leaf_wetness_hours", "thdi_72h", "vpd_kpa", "gdd", "prw"]


def load_data(name: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    frame = pd.read_csv(DATA / f"{name}.csv")
    return (frame[FEATURES].to_numpy(dtype=np.float32), frame["severity_pct"].to_numpy(dtype=np.float32),
            frame["risk_class"].to_numpy(dtype=np.int64), frame["velocity"].to_numpy(dtype=np.float32))


def metrics(severity: np.ndarray, risk: np.ndarray, velocity: np.ndarray, targets: tuple[np.ndarray, np.ndarray, np.ndarray]) -> dict[str, float]:
    target_severity, target_risk, target_velocity = targets
    return {"severity_mae": float(mean_absolute_error(target_severity, severity)),
            "risk_macro_f1": float(f1_score(target_risk, risk, average="macro", zero_division=0)),
            "velocity_r2": float(r2_score(target_velocity, velocity))}


def latency_ms(predict) -> float:
    for _ in range(3):
        predict()
    start = time.perf_counter()
    for _ in range(10):
        predict()
    return (time.perf_counter() - start) * 1000 / 10


def benchmark() -> dict[str, object]:
    x_train, y_severity, y_risk, y_velocity = load_data("train")
    x_test, test_severity, test_risk, test_velocity = load_data("test")
    targets = (test_severity, test_risk, test_velocity)
    results: dict[str, object] = {}

    classical = {
        "decision_tree": (DecisionTreeRegressor(max_depth=12, random_state=42), DecisionTreeClassifier(max_depth=12, random_state=42)),
        "random_forest": (RandomForestRegressor(n_estimators=120, random_state=42, n_jobs=1), RandomForestClassifier(n_estimators=120, random_state=42, n_jobs=1)),
        "xgboost": (XGBRegressor(n_estimators=120, max_depth=6, learning_rate=0.05, objective="reg:squarederror", n_jobs=1, random_state=42), XGBClassifier(n_estimators=120, max_depth=6, learning_rate=0.05, objective="multi:softmax", num_class=4, eval_metric="mlogloss", n_jobs=1, random_state=42)),
    }
    for name, (regressor, classifier) in classical.items():
        regressor.fit(x_train, np.column_stack((y_severity, y_velocity)))
        classifier.fit(x_train, y_risk)
        predictions = regressor.predict(x_test)
        predict = lambda: (regressor.predict(x_test), classifier.predict(x_test))
        results[name] = {**metrics(predictions[:, 0], classifier.predict(x_test), predictions[:, 1], targets), "inference_latency_ms": latency_ms(predict)}

    checkpoint = torch.load(WEIGHTS / "agrometrics_multitask.pt", map_location="cpu", weights_only=False)
    model = MultiTaskNet(input_dim=len(FEATURES))
    model.load_state_dict(checkpoint["model"])
    model.eval()
    tensor = torch.from_numpy(x_test)

    def predict_torch() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
        with torch.inference_mode():
            output = model(tensor)
        return output["severity"].numpy(), output["risk_logits"].argmax(1).numpy(), output["velocity"].numpy()

    severity, risk, velocity = predict_torch()
    results["pytorch_multitask"] = {**metrics(severity, risk, velocity, targets), "inference_latency_ms": latency_ms(predict_torch)}
    output = {"dataset": {"train_rows": len(x_train), "test_rows": len(x_test)}, "metrics": results}
    (WEIGHTS / "benchmark_results.json").write_text(json.dumps(output, indent=2), encoding="utf-8")
    return output


if __name__ == "__main__":
    print(json.dumps(benchmark(), indent=2))

