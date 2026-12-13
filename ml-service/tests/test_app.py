from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parents[1]))
from app import app


def test_health_and_prediction_contract():
    client = app.test_client()
    health = client.get("/health")
    assert health.status_code == 200
    response = client.post("/predict", json={"temperature_c": 25, "relative_humidity_pct": 90, "soil_moisture_pct": 55, "leaf_wetness_hours": 8, "crop_stage": "flowering"})
    assert response.status_code == 200
    body = response.get_json()
    assert {"severity_pct", "risk_class", "risk_label", "velocity", "confidence"}.issubset(body)
    assert 0 <= body["severity_pct"] <= 100

