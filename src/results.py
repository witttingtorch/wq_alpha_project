import csv
from pathlib import Path

RESULTS_PATH = Path("data/results.csv")

FIELDNAMES = [
    "id",
    "wq_id",
    "status",
    "submitted_at",
    "sharpe",
    "fitness",
    "turnover",
    "drawdown",
    "margin",
]


def _load_results() -> list[dict]:
    if not RESULTS_PATH.exists() or RESULTS_PATH.stat().st_size == 0:
        return []
    with open(RESULTS_PATH, "r", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader)


def _write_results(rows: list[dict]):
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(rows)


def save_result(result: dict):
    """Append or update a result row in results.csv by alpha id."""
    rows = _load_results()

    # Update existing row if alpha id already present
    for row in rows:
        if row["id"] == result["id"]:
            row.update({k: result.get(k, "") for k in FIELDNAMES})
            _write_results(rows)
            print(f"    [results.csv] Updated row for {result['id']}")
            return

    # Otherwise append new row
    rows.append({k: result.get(k, "") for k in FIELDNAMES})
    _write_results(rows)
    print(f"    [results.csv] Saved new row for {result['id']}")


def print_results():
    """Pretty-print all results from results.csv."""
    rows = _load_results()
    if not rows:
        print("No results yet.")
        return

    print(f"\n{'ID':<12} {'Status':<12} {'Sharpe':<10} {'Fitness':<10} {'Turnover':<10} {'Submitted At'}")
    print("-" * 75)
    for row in rows:
        print(
            f"{row['id']:<12} {row['status']:<12} {row['sharpe']:<10} "
            f"{row['fitness']:<10} {row['turnover']:<10} {row['submitted_at']}"
        )