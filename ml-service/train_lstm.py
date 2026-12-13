"""Build and train chronological 7-day LSTM sequences."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import Tensor, nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.preprocessing import MinMaxScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models.lstm_multitask import LSTMMultiTaskNet
from models.loss import HomoscedasticMultiTaskLoss

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data-pipeline" / "processed"
WEIGHTS = Path(__file__).resolve().parent / "weights"
FEATURES = ["temperature_c", "relative_humidity_pct", "soil_moisture_pct", "leaf_wetness_hours", "thdi_72h", "vpd_kpa", "gdd", "prw"]
SEQUENCE_LENGTH = 168


def make_sequences(frame: pd.DataFrame, scaler: MinMaxScaler, split: str) -> TensorDataset:
    sequences: list[np.ndarray] = []
    targets: list[tuple[float, int, float]] = []
    for _, group in frame.groupby(["location", "crop"], sort=False):
        group = group.sort_values("timestamp").reset_index(drop=True)
        boundary_1, boundary_2 = int(len(group) * 0.70), int(len(group) * 0.85)
        scaled = scaler.transform(group[FEATURES])
        for index in range(SEQUENCE_LENGTH, len(group)):
            partition = "train" if index < boundary_1 else "val" if index < boundary_2 else "test"
            if partition == split:
                sequences.append(scaled[index - SEQUENCE_LENGTH:index].astype(np.float32))
                row = group.iloc[index]
                targets.append((float(row["severity_pct"]), int(row["risk_class"]), float(row["velocity"])))
    if not sequences:
        raise ValueError(f"No sequences created for split {split}")
    values = torch.tensor(np.stack(sequences), dtype=torch.float32)
    target_frame = torch.tensor(targets, dtype=torch.float32)
    return TensorDataset(values, target_frame[:, 0], target_frame[:, 1].long(), target_frame[:, 2])


def train_lstm(epochs: int = 8, batch_size: int = 64, seed: int = 42) -> dict[str, object]:
    torch.manual_seed(seed)
    frame = pd.read_csv(DATA / "features.csv", parse_dates=["timestamp"])
    training_rows = []
    for _, group in frame.groupby(["location", "crop"], sort=False):
        group = group.sort_values("timestamp")
        training_rows.append(group.iloc[: int(len(group) * 0.70)])
    scaler = MinMaxScaler().fit(pd.concat(training_rows)[FEATURES])
    train_set = make_sequences(frame, scaler, "train")
    val_set = make_sequences(frame, scaler, "val")
    train_loader = DataLoader(train_set, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_set, batch_size=batch_size)
    model, criterion = LSTMMultiTaskNet(input_dim=len(FEATURES), sequence_length=SEQUENCE_LENGTH), HomoscedasticMultiTaskLoss()
    optimizer = torch.optim.AdamW([*model.parameters(), *criterion.parameters()], lr=1e-3, weight_decay=1e-4)
    history: list[dict[str, float]] = []
    best = float("inf")
    WEIGHTS.mkdir(exist_ok=True)
    checkpoint = WEIGHTS / "agrometrics_lstm.pt"
    for epoch in range(1, epochs + 1):
        model.train(); criterion.train(); train_total = 0.0
        for features, severity, risk, velocity in train_loader:
            optimizer.zero_grad(set_to_none=True)
            losses = criterion(model(features), {"severity": severity, "risk": risk, "velocity": velocity})
            losses["total"].backward(); nn.utils.clip_grad_norm_([*model.parameters(), *criterion.parameters()], 1.0); optimizer.step()
            train_total += float(losses["total"].detach()) * len(features)
        model.eval(); criterion.eval(); val_total = 0.0
        with torch.no_grad():
            for features, severity, risk, velocity in val_loader:
                losses = criterion(model(features), {"severity": severity, "risk": risk, "velocity": velocity})
                val_total += float(losses["total"]) * len(features)
        train_loss, val_loss = train_total / len(train_set), val_total / len(val_set)
        history.append({"epoch": epoch, "train_loss": train_loss, "val_loss": val_loss})
        if val_loss < best:
            best = val_loss
            torch.save({"model": model.state_dict(), "loss": criterion.state_dict(), "input_dim": len(FEATURES), "sequence_length": SEQUENCE_LENGTH, "features": FEATURES}, checkpoint)
    summary = {"epochs": epochs, "train_sequences": len(train_set), "val_sequences": len(val_set), "best_val_loss": best, "checkpoint": str(checkpoint), "history": history}
    (WEIGHTS / "lstm_training_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(); parser.add_argument("--epochs", type=int, default=8); parser.add_argument("--batch-size", type=int, default=64)
    args = parser.parse_args(); print(json.dumps(train_lstm(args.epochs, args.batch_size), indent=2))

