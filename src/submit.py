import json
from datetime import datetime, timezone
from pathlib import Path

from src.auth import get_session
from src.results import save_result
from src.utils import load_alpha_py

SUBMITTED_PATH = Path("data/submitted.json")


def load_submitted() -> dict:
    if SUBMITTED_PATH.exists() and SUBMITTED_PATH.stat().st_size > 0:
        with open(SUBMITTED_PATH, "r") as f:
            return json.load(f)
    return {"submitted": []}


def save_submitted(data: dict) -> None:
    with open(SUBMITTED_PATH, "w") as f:
        json.dump(data, f, indent=2)


def update_submitted(alpha_id: str, status: str, notes: str = "") -> None:
    data = load_submitted()
    for entry in data["submitted"]:
        if entry["id"] == alpha_id:
            entry["status"] = status
            entry["submitted_at"] = datetime.now(timezone.utc).isoformat()
            if notes:
                entry["notes"] = notes
            break
    save_submitted(data)


def submit_alpha(alpha_id: str, alpha_path: str) -> None:
    """Submit a single alpha to WorldQuant Brain and record the result."""
    print(f"[+] Submitting {alpha_id} ...")

    alpha = load_alpha_py(alpha_path)
    session = get_session()

    response = session.post(
        "https://api.worldquantbrain.com/alphas",
        json=alpha,
    )

    if response.status_code in (200, 201):
        result = response.json()
        alpha_wq_id: str = result.get("id", "unknown")
        is_data: dict = result.get("is", {})
        sharpe   = is_data.get("sharpe")
        fitness  = is_data.get("fitness")
        turnover = is_data.get("turnover")
        drawdown = is_data.get("drawdown")
        margin   = is_data.get("margin")

        print(f"    [OK] Brain ID: {alpha_wq_id}")
        print(f"    Sharpe: {sharpe} | Fitness: {fitness} | Turnover: {turnover}")

        update_submitted(alpha_id, status="submitted", notes=f"Brain ID: {alpha_wq_id}")

        save_result({
            "id":           alpha_id,
            "wq_id":        alpha_wq_id,
            "status":       "submitted",
            "submitted_at": datetime.now(timezone.utc).isoformat(),
            "sharpe":       sharpe,
            "fitness":      fitness,
            "turnover":     turnover,
            "drawdown":     drawdown,
            "margin":       margin,
        })

    else:
        error_msg = response.text
        print(f"    [FAIL] {response.status_code}: {error_msg}")
        update_submitted(alpha_id, status="failed", notes=error_msg[:120])

        save_result({
            "id":           alpha_id,
            "wq_id":        None,
            "status":       "failed",
            "submitted_at": datetime.now(timezone.utc).isoformat(),
            "sharpe":       None,
            "fitness":      None,
            "turnover":     None,
            "drawdown":     None,
            "margin":       None,
        })