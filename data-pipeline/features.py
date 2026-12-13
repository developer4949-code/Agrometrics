"""Epidemiological feature engineering and train/validation/test materialization."""
from __future__ import annotations
from pathlib import Path
import pickle
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import MinMaxScaler

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "processed" / "aligned.csv"
OUT = ROOT / "processed"
FEATURES = ["temperature_c", "relative_humidity_pct", "soil_moisture_pct", "leaf_wetness_hours", "thdi_72h", "vpd_kpa", "gdd", "prw"]


def engineer(input_path: Path = INPUT) -> pd.DataFrame:
    frame = pd.read_csv(input_path, parse_dates=["timestamp"])
    outputs = []
    for _, group in frame.groupby(["location", "crop"], sort=False):
        group = group.sort_values("timestamp").copy()
        temp, rh = group["temperature_c"], group["relative_humidity_pct"]
        favorable = ((temp.between(20, 28)) & (rh >= 85)).astype(float)
        group["thdi_72h"] = favorable.rolling(72, min_periods=1).sum()
        es = 0.61078 * np.exp((17.27 * temp) / (temp + 237.3))
        group["vpd_kpa"] = es * (1 - rh / 100)
        group["gdd"] = ((temp - 10).clip(lower=0) / 24).cumsum()
        group["prw"] = (0.1 + 0.9 * (group["gdd"] / 120).clip(0, 1)).clip(0.1, 1.0)
        risk_signal = 0.55 * group["thdi_72h"] / 72 + 0.30 * (rh / 100) + 0.15 * group["leaf_wetness_hours"] / 12
        group["severity_pct"] = (135 * risk_signal * group["prw"]).clip(0, 100)
        group["risk_class"] = pd.cut(group["severity_pct"], [-1, 25, 50, 75, 101], labels=False).astype(int)
        group["velocity"] = group["severity_pct"].diff(72).div(3).fillna(0)
        outputs.append(group)
    result = pd.concat(outputs, ignore_index=True)
    if Path(input_path).resolve() == INPUT.resolve():
        result.to_csv(OUT / "features.csv", index=False)
    return result


def materialize(frame: pd.DataFrame) -> None:
    OUT.mkdir(exist_ok=True)
    train, remainder = train_test_split(frame, test_size=0.30, random_state=42, stratify=frame["risk_class"])
    val, test = train_test_split(remainder, test_size=0.50, random_state=42, stratify=remainder["risk_class"])
    scaler = MinMaxScaler().fit(train[FEATURES])
    with (OUT / "scaler.pkl").open("wb") as handle:
        pickle.dump(scaler, handle)
    for name, subset in [("train", train), ("val", val), ("test", test)]:
        transformed = subset.copy()
        transformed[FEATURES] = scaler.transform(transformed[FEATURES])
        transformed.to_csv(OUT / f"{name}.csv", index=False)


if __name__ == "__main__":
    engineered = engineer()
    materialize(engineered)
    print(f"Wrote engineered data and 70/15/15 splits to {OUT}")

