import csv
import json
from pathlib import Path
from typing import Any, Dict, List


def _ensure_parent_dir(path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)


def save_metrics_json(metrics: Dict[str, Any], path: str) -> None:
    _ensure_parent_dir(path)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, sort_keys=True)


def save_metrics_csv(metrics: Dict[str, Any], path: str) -> None:
    _ensure_parent_dir(path)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(metrics.keys()))
        writer.writeheader()
        writer.writerow(metrics)


def save_timeseries_csv(rows: List[Dict[str, Any]], path: str) -> None:
    _ensure_parent_dir(path)
    if rows:
        fieldnames = list(rows[0].keys())
    else:
        fieldnames = ["date", "portfolio_value", "cash", "position_value", "daily_return"]

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        if rows:
            writer.writerows(rows)


def save_summary_csv(rows: List[Dict[str, Any]], path: str) -> None:
    _ensure_parent_dir(path)
    if not rows:
        return

    fieldnames = list(rows[0].keys())
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
