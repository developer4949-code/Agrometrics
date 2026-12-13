"""Hourly alignment, spike filtering, and interpolation."""
from __future__ import annotations
from pathlib import Path
import pandas as pd
from scipy.interpolate import CubicSpline

ROOT = Path(__file__).resolve().parent
INPUT = ROOT / "processed" / "merged_raw.csv"
OUTPUT = ROOT / "processed" / "aligned.csv"
NUMERIC = ["temperature_c", "relative_humidity_pct", "soil_moisture_pct", "leaf_wetness_hours"]


def _align(group: pd.DataFrame) -> pd.DataFrame:
    group = group.sort_values("timestamp").set_index("timestamp")
    full_index = pd.date_range(group.index.min().floor("h"), group.index.max().ceil("h"), freq="h", tz="UTC")
    result = group.reindex(full_index)
    for column in NUMERIC:
        series = result[column].rolling(5, center=True, min_periods=1).median()
        known = series.dropna()
        if len(known) >= 4:
            x = (known.index - known.index[0]).total_seconds().to_numpy()
            xi = (result.index - known.index[0]).total_seconds().to_numpy()
            result[column] = CubicSpline(x, known.to_numpy(), extrapolate=True)(xi)
        else:
            result[column] = series.interpolate(limit_direction="both")
    result["location"] = group["location"].dropna().iloc[0]
    result["crop"] = group["crop"].dropna().iloc[0]
    return result.reset_index(names="timestamp")


def preprocess(input_path: Path = INPUT, output_path: Path = OUTPUT) -> pd.DataFrame:
    frame = pd.read_csv(input_path, parse_dates=["timestamp"])
    aligned = pd.concat([_align(g) for _, g in frame.groupby(["location", "crop"], sort=False)], ignore_index=True)
    aligned["relative_humidity_pct"] = aligned["relative_humidity_pct"].clip(0, 100)
    aligned["soil_moisture_pct"] = aligned["soil_moisture_pct"].clip(0, 100)
    aligned["leaf_wetness_hours"] = aligned["leaf_wetness_hours"].clip(0, 24)
    aligned.to_csv(output_path, index=False)
    return aligned


if __name__ == "__main__":
    data = preprocess()
    print(f"Wrote {len(data):,} aligned hourly rows to {OUTPUT}")

