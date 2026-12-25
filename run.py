"""Fit a U.S. rate-factor basis once and measure held-out reconstruction error."""
import csv
from datetime import date
import hashlib
import json
from pathlib import Path

import numpy as np
from fetch import YEARS

ROOT = Path(__file__).resolve().parent
DIGEST = "98d73786d983afcf2a930e0720075811576ac7680d4ae5fc0f14cee6515c5700"


def load():
    path = ROOT / "yields.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Check snapshot against the reviewed US Treasury extract")
    with path.open(encoding="utf8", newline="") as f:
        reader = csv.reader(f)
        if next(reader) != ["date", *[str(t) + "y" for t in YEARS]]:
            raise ValueError("Maturity mismatch")
        rows = list(reader)
    dates = [date.fromisoformat(row[0]) for row in rows]
    levels = np.array([row[1:] for row in rows], dtype=float)
    if dates != sorted(set(dates)) or levels.shape != (998, 8) or not np.isfinite(levels).all():
        raise ValueError("Expected unique ordered dates and complete rates")
    return dates[1:], np.diff(levels, axis=0) * 100


def fit(train):
    center = train.mean(axis=0)
    _, singular, axes = np.linalg.svd(train - center, full_matrices=False)
    # Orient the largest absolute weight positively to make signs deterministic.
    for axis in axes:
        if axis[np.argmax(abs(axis))] < 0:
            axis *= -1
    return center, axes, singular**2 / sum(singular**2)


def residuals(data, center, basis):
    deviations = data - center
    return deviations - (deviations @ basis.T) @ basis


def analyze(dates, moves):
    split = sum(d.year < 2025 for d in dates)
    train, test = moves[:split], moves[split:]
    test_dates = dates[split:]
    center, axes, shares = fit(train)
    bases = {"parallel": np.ones((1, len(YEARS))) / np.sqrt(len(YEARS)),
             "one": axes[:1], "two": axes[:2], "three": axes[:3]}
    output = {"train_changes": split, "test_changes": len(test),
              "tenors": YEARS, "loadings": axes[:3].round(6).tolist(),
              "train_variance_pct": (100 * shares[:3]).round(3).tolist(),
              "models": {}}
    for name, basis in bases.items():
        errors = residuals(test, center, basis)
        daily = np.sqrt(np.mean(errors**2, axis=1))
        worst = int(np.argmax(daily))
        output["models"][name] = {
            "rmse_bp": round(float(np.sqrt(np.mean(errors**2))), 4),
            "by_tenor_bp": np.sqrt(np.mean(errors**2, axis=0)).round(4).tolist(),
            "daily_p95_bp": round(float(np.percentile(daily, 95)), 4),
            "worst_day": test_dates[worst].isoformat(),
            "worst_rmse_bp": round(float(daily[worst]), 4),
            "monthly_rmse_bp": [
                round(float(np.sqrt(np.mean(errors[[d.month == m for d in test_dates]]**2))), 4)
                for m in range(1, 13)]}
    return output


if __name__ == "__main__":
    result = analyze(*load())
    from chart import figure
    (ROOT / "comparison.svg").write_text(figure(result["models"]), encoding="utf8", newline="\n")
    (ROOT / "results.json").write_text(json.dumps(result, indent=2) + "\n",
                                       encoding="utf8", newline="\n")
    print(result["train_variance_pct"])
    for name, stats in result["models"].items():
        print(name, stats)
