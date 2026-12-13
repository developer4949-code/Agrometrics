"""Acquire and harmonize telemetry into a validated raw dataset."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "raw"
PROCESSED = ROOT / "processed"
OUTPUT = PROCESSED / "merged_raw.csv"
SEED = int(os.getenv("AGROMETRICS_RANDOM_SEED", "42"))
REQUIRED = ["timestamp", "location", "crop", "temperature_c", "relative_humidity_pct", "soil_moisture_pct", "leaf_wetness_hours"]


def _synthetic(rows: int = 5000, seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    locations = [("Habiganj", 24.3745, 91.4156), ("Narrabri", -30.328, 149.784), ("Dapoli", 17.759, 73.185)]
    crops = np.array(["rice", "wheat", "tomato", "potato"])
    timestamps = pd.date_range("2024-01-01", periods=rows, freq="h", tz="UTC")
    loc_idx = rng.integers(0, len(locations), rows)
    hour = timestamps.hour.to_numpy()
    seasonal = 3.5 * np.sin(np.arange(rows) / (24 * 30))
    temp = 24 + 6 * np.sin((hour - 8) * np.pi / 12) + seasonal + rng.normal(0, 1.5, rows)
    rh = np.clip(82 - 18 * np.sin((hour - 8) * np.pi / 12) - seasonal + rng.normal(0, 5, rows), 35, 100)
    wet = np.clip((rh - 75) / 7 + rng.normal(0, 1, rows), 0, 12)
    soil = np.clip(55 + 12 * np.sin(np.arange(rows) / (24 * 9)) + rng.normal(0, 5, rows), 5, 95)
    return pd.DataFrame({
        "timestamp": timestamps.astype(str), "location": np.array(locations, dtype=object)[loc_idx, 0],
        "latitude": np.array(locations)[loc_idx, 1], "longitude": np.array(locations)[loc_idx, 2],
        "crop": rng.choice(crops, rows), "temperature_c": np.round(temp, 2),
        "relative_humidity_pct": np.round(rh, 2), "soil_moisture_pct": np.round(soil, 2),
        "leaf_wetness_hours": np.round(wet, 2), "source": "synthetic_fallback",
    })


def _open_meteo(location: str, lat: float, lon: float, start: str, end: str) -> pd.DataFrame:
    url = os.getenv("OPEN_METEO_ARCHIVE_URL", "https://archive-api.open-meteo.com/v1/archive")
    params = {"latitude": lat, "longitude": lon, "start_date": start, "end_date": end,
              "hourly": "temperature_2m,relative_humidity_2m,soil_moisture_0_to_7cm,leaf_wetness_probability",
              "timezone": "UTC"}
    response = requests.get(url, params=params, timeout=30)
    response.raise_for_status()
    payload = response.json()["hourly"]
    frame = pd.DataFrame({"timestamp": payload["time"], "location": location, "latitude": lat, "longitude": lon,
                          "crop": "rice", "temperature_c": payload["temperature_2m"],
                          "relative_humidity_pct": payload["relative_humidity_2m"],
                          "soil_moisture_pct": np.asarray(payload["soil_moisture_0_to_7cm"], dtype=float) * 100,
                          "leaf_wetness_hours": np.asarray(payload["leaf_wetness_probability"], dtype=float) / 100,
                          "source": "open_meteo_archive"})
    return frame


def _validate(frame: pd.DataFrame) -> pd.DataFrame:
    missing = sorted(set(REQUIRED) - set(frame.columns))
    if missing:
        raise ValueError(f"Missing required telemetry columns: {missing}")
    result = frame.copy()
    result["timestamp"] = pd.to_datetime(result["timestamp"], utc=True)
    numeric = ["temperature_c", "relative_humidity_pct", "soil_moisture_pct", "leaf_wetness_hours"]
    result[numeric] = result[numeric].apply(pd.to_numeric, errors="coerce")
    result = result.dropna(subset=REQUIRED).drop_duplicates(subset=["timestamp", "location", "crop"])
    bounds = {"temperature_c": (-10, 60), "relative_humidity_pct": (0, 100), "soil_moisture_pct": (0, 100), "leaf_wetness_hours": (0, 24)}
    for column, (low, high) in bounds.items():
        result = result[result[column].between(low, high)]
    return result.sort_values(["location", "crop", "timestamp"]).reset_index(drop=True)


def ingest(download: bool = True) -> pd.DataFrame:
    RAW.mkdir(exist_ok=True)
    PROCESSED.mkdir(exist_ok=True)
    frames: list[pd.DataFrame] = []
    for path in sorted(RAW.glob("*.csv")):
        frames.append(pd.read_csv(path))
    if download and not frames:
        locations = [("Habiganj", 24.3745, 91.4156), ("Narrabri", -30.328, 149.784), ("Dapoli", 17.759, 73.185)]
        start, end = os.getenv("AGROMETRICS_START_DATE", "2024-01-01"), os.getenv("AGROMETRICS_END_DATE", "2024-03-31")
        try:
            frames = [_open_meteo(*item, start, end) for item in locations]
        except (requests.RequestException, KeyError, ValueError) as exc:
            print(f"Open-Meteo download unavailable ({exc}); using deterministic fallback.")
    merged = _validate(pd.concat(frames, ignore_index=True) if frames else _synthetic())
    merged.to_csv(OUTPUT, index=False)
    return merged


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--download", action="store_true", help="Attempt Open-Meteo archive download when raw CSVs are absent")
    args = parser.parse_args()
    data = ingest(download=args.download)
    print(f"Wrote {len(data):,} validated rows to {OUTPUT}")

