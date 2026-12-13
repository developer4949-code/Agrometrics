"""Flask inference API for Agrometrics telemetry."""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from flask import Flask, jsonify, request
from flask_cors import CORS
from sklearn.preprocessing import MinMaxScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import MultiTaskNet

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data-pipeline" / "processed"
WEIGHTS = Path(__file__).resolve().parent / "weights"
FEATURES = ["temperature_c", "relative_humidity_pct", "soil_moisture_pct", "leaf_wetness_hours", "thdi_72h", "vpd_kpa", "gdd", "prw"]
STAGES = {"seedling": 0.15, "vegetative": 0.40, "flowering": 0.70, "fruiting": 0.90, "maturity": 1.0}


def load_model() -> MultiTaskNet:
    checkpoint = torch.load(WEIGHTS / "agrometrics_multitask.pt", map_location="cpu", weights_only=False)
    model = MultiTaskNet(input_dim=checkpoint["input_dim"])
    model.load_state_dict(checkpoint["model"])
    model.eval()
    return model


MODEL = load_model()
try:
    with (DATA / "scaler.pkl").open("rb") as handle:
        SCALER = pickle.load(handle)
except (ModuleNotFoundError, AttributeError, ValueError, ImportError):
    SCALER = MinMaxScaler().fit(pd.read_csv(DATA / "features.csv")[FEATURES])


def engineer_payload(payload: dict) -> np.ndarray:
    required = ["temperature_c", "relative_humidity_pct", "soil_moisture_pct", "leaf_wetness_hours"]
    missing = [key for key in required if key not in payload]
    if missing:
        raise ValueError(f"Missing telemetry fields: {missing}")
    temperature = float(payload["temperature_c"])
    humidity = float(payload["relative_humidity_pct"])
    soil_moisture = float(payload["soil_moisture_pct"])
    leaf_wetness = float(payload["leaf_wetness_hours"])
    if not -10 <= temperature <= 60 or not 0 <= humidity <= 100 or not 0 <= soil_moisture <= 100 or not 0 <= leaf_wetness <= 24:
        raise ValueError("Telemetry values are outside physical bounds")
    vapor_pressure = 0.61078 * np.exp((17.27 * temperature) / (temperature + 237.3))
    vpd = vapor_pressure * (1 - humidity / 100)
    history = payload.get("telemetry_history", [])
    favorable = [20 <= float(item.get("temperature_c", temperature)) <= 28 and float(item.get("relative_humidity_pct", humidity)) >= 85 for item in history[-72:]]
    thdi = float(sum(favorable) if favorable else (72 if 20 <= temperature <= 28 and humidity >= 85 else 0))
    stage_value = payload.get("crop_stage", 0.5)
    stage_fraction = STAGES.get(str(stage_value).lower(), float(stage_value) if isinstance(stage_value, (int, float)) else 0.5)
    stage_fraction = float(np.clip(stage_fraction, 0.0, 1.0))
    gdd = float(payload.get("gdd", max(temperature - 10, 0) * 24 * stage_fraction))
    prw = float(np.clip(0.1 + 0.9 * gdd / 120, 0.1, 1.0))
    values = np.array([[temperature, humidity, soil_moisture, leaf_wetness, thdi, vpd, gdd, prw]], dtype=np.float32)
    return SCALER.transform(pd.DataFrame(values, columns=FEATURES)).astype(np.float32)


def predict(payload: dict) -> dict[str, object]:
    features = torch.from_numpy(engineer_payload(payload))
    with torch.inference_mode():
        output = MODEL(features)
        probabilities = torch.softmax(output["risk_logits"], dim=1)[0]
    risk = int(probabilities.argmax())
    return {"severity_pct": round(float(output["severity"][0]), 3), "risk_class": risk,
            "risk_label": ["low", "moderate", "high", "critical"][risk],
            "velocity": round(float(output["velocity"][0]), 3), "confidence": round(float(probabilities[risk]), 4)}


app = Flask(__name__)
CORS(app)


@app.get("/health")
def health():
    return jsonify({"status": "ok", "model": "agrometrics_multitask", "input_features": len(FEATURES)})


@app.post("/predict")
def prediction():
    try:
        return jsonify(predict(request.get_json(silent=True) or {}))
    except (TypeError, ValueError, KeyError) as exc:
        return jsonify({"error": str(exc)}), 400


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

