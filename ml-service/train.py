"""Train the Agrometrics multi-task network from engineered CSV splits."""
from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import Tensor, nn
from torch.utils.data import DataLoader, TensorDataset

sys.path.insert(0, str(Path(__file__).resolve().parent))
from models import MultiTaskNet
from models.loss import HomoscedasticMultiTaskLoss

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data-pipeline" / "processed"
WEIGHTS = Path(__file__).resolve().parent / "weights"
FEATURES = ["temperature_c", "relative_humidity_pct", "soil_moisture_pct", "leaf_wetness_hours", "thdi_72h", "vpd_kpa", "gdd", "prw"]


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def load_split(path: Path) -> TensorDataset:
    frame = pd.read_csv(path)
    feature_tensor = torch.tensor(frame[FEATURES].to_numpy(dtype=np.float32))
    severity = torch.tensor(frame["severity_pct"].to_numpy(dtype=np.float32))
    risk = torch.tensor(frame["risk_class"].to_numpy(dtype=np.int64))
    velocity = torch.tensor(frame["velocity"].to_numpy(dtype=np.float32))
    return TensorDataset(feature_tensor, severity, risk, velocity)


def _batch_loss(model: nn.Module, criterion: HomoscedasticMultiTaskLoss, batch: tuple[Tensor, ...]) -> dict[str, Tensor]:
    features, severity, risk, velocity = batch
    predictions = model(features)
    return criterion(predictions, {"severity": severity, "risk": risk, "velocity": velocity})


def run_epoch(model: nn.Module, criterion: HomoscedasticMultiTaskLoss, loader: DataLoader, optimizer: torch.optim.Optimizer | None) -> float:
    training = optimizer is not None
    model.train(training)
    criterion.train(training)
    total, examples = 0.0, 0
    for batch in loader:
        if training:
            optimizer.zero_grad(set_to_none=True)
        losses = _batch_loss(model, criterion, batch)
        if training:
            losses["total"].backward()
            nn.utils.clip_grad_norm_([*model.parameters(), *criterion.parameters()], max_norm=1.0)
            optimizer.step()
        size = batch[0].shape[0]
        total += float(losses["total"].detach()) * size
        examples += size
    return total / max(examples, 1)


def train(epochs: int = 40, batch_size: int = 128, patience: int = 8, seed: int = 42) -> dict[str, object]:
    seed_everything(seed)
    train_loader = DataLoader(load_split(DATA / "train.csv"), batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(load_split(DATA / "val.csv"), batch_size=batch_size, shuffle=False)
    model, criterion = MultiTaskNet(input_dim=len(FEATURES)), HomoscedasticMultiTaskLoss()
    optimizer = torch.optim.AdamW([*model.parameters(), *criterion.parameters()], lr=1e-3, weight_decay=1e-4)
    best_loss, best_epoch, stale = float("inf"), 0, 0
    history: list[dict[str, float]] = []
    WEIGHTS.mkdir(exist_ok=True)
    checkpoint = WEIGHTS / "agrometrics_multitask.pt"
    for epoch in range(1, epochs + 1):
        train_loss = run_epoch(model, criterion, train_loader, optimizer)
        with torch.no_grad():
            val_loss = run_epoch(model, criterion, val_loader, None)
        history.append({"epoch": epoch, "train_loss": train_loss, "val_loss": val_loss})
        if val_loss < best_loss:
            best_loss, best_epoch, stale = val_loss, epoch, 0
            torch.save({"model": model.state_dict(), "loss": criterion.state_dict(), "input_dim": len(FEATURES), "features": FEATURES, "epoch": epoch}, checkpoint)
        else:
            stale += 1
        if stale >= patience:
            break
    summary = {"best_epoch": best_epoch, "best_val_loss": best_loss, "epochs_run": len(history), "checkpoint": str(checkpoint), "history": history}
    (WEIGHTS / "training_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--epochs", type=int, default=40)
    parser.add_argument("--batch-size", type=int, default=128)
    parser.add_argument("--patience", type=int, default=8)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    result = train(args.epochs, args.batch_size, args.patience, args.seed)
    print(json.dumps({key: value for key, value in result.items() if key != "history"}, indent=2))

