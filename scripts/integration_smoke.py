"""Smoke-test the containerized ML and Spring Boot service contracts."""
from __future__ import annotations

import json
import os
import sys
import time
from urllib.error import URLError
from urllib.request import Request, urlopen


def get(url: str) -> dict:
    with urlopen(url, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def post(url: str, payload: dict) -> dict:
    request = Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
    with urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


def wait_for(url: str, attempts: int = 30) -> dict:
    last_error = None
    for _ in range(attempts):
        try:
            return get(url)
        except (URLError, TimeoutError) as error:
            last_error = error
            time.sleep(2)
    raise RuntimeError(f"Service did not become ready: {url}: {last_error}")


def main() -> int:
    ml_url, backend_url = os.getenv("ML_URL", "http://localhost:5000"), os.getenv("BACKEND_URL", "http://localhost:8080")
    health = wait_for(f"{ml_url}/health")
    prediction = post(f"{ml_url}/predict", {"temperature_c": 25, "relative_humidity_pct": 88, "soil_moisture_pct": 55, "leaf_wetness_hours": 6, "crop_stage": "flowering"})
    history = wait_for(f"{backend_url}/api/v1/history")
    assert health.get("status") == "ok"
    assert {"severity_pct", "risk_class", "velocity"}.issubset(prediction)
    assert isinstance(history, list)
    print(json.dumps({"ml_health": health, "prediction": prediction, "backend_history_records": len(history)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

