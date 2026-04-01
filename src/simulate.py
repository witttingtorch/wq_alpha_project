import time
from datetime import datetime, timezone

from src.auth import get_session
from src.results import save_result
from src.utils import load_alpha_py, passes_thresholds

SIMULATE_URL = "https://api.worldquantbrain.com/alphas"


def poll_simulation(session, alpha_id: str, poll_interval: int = 5, timeout: int = 300) -> dict | None:
    """Poll WQ Brain until simulation is complete or timeout is reached."""
    url = f"{SIMULATE_URL}/{alpha_id}"
    elapsed = 0

    while elapsed < timeout:
        response = session.get(url)

        if response.status_code != 200:
            print(f"    [!] Poll error {response.status_code}: {response.text}")
            return None

        data: dict = response.json()
        status: str = data.get("status", "")

        if status == "COMPLETE":
            return data
        elif status == "FAILED":
            print(f"    [!] Simulation failed on Brain side.")
            return None

        print(f"    [~] Status: {status} — waiting {poll_interval}s ...")
        time.sleep(poll_interval)
        elapsed += poll_interval

    print(f"    [!] Simulation timed out after {timeout}s.")
    return None


def extract_is_metrics(data: dict) -> dict:
    """Extract in-sample performance metrics from simulation result."""
    is_data: dict = data.get("is", {})
    return {
        "sharpe":   is_data.get("sharpe"),
        "fitness":  is_data.get("fitness"),
        "turnover": is_data.get("turnover"),
        "drawdown": is_data.get("drawdown"),
        "margin":   is_data.get("margin"),
    }


def simulate_alpha(alpha_id: str, alpha_path: str) -> None:
    """
    Simulate a single alpha on WQ Brain, poll until complete,
    and save the result to results.csv.
    """
    print(f"\n[+] Simulating {alpha_id} ...")

    alpha = load_alpha_py(alpha_path)
    session = get_session()

    response = session.post(SIMULATE_URL, json=alpha)

    if response.status_code not in (200, 201):
        print(f"    [FAIL] Submission error {response.status_code}: {response.text}")
        save_result({
            "id": alpha_id, "wq_id": None, "status": "error",
            "submitted_at": datetime.now(timezone.utc).isoformat(),
            "sharpe": None, "fitness": None,
            "turnover": None, "drawdown": None, "margin": None,
        })
        return

    result: dict = response.json()
    wq_id: str = result.get("id", "unknown")
    print(f"    [OK] Brain alpha ID: {wq_id} — polling for results ...")

    final = poll_simulation(session, wq_id)

    if final is None:
        save_result({
            "id": alpha_id, "wq_id": wq_id, "status": "failed",
            "submitted_at": datetime.now(timezone.utc).isoformat(),
            "sharpe": None, "fitness": None,
            "turnover": None, "drawdown": None, "margin": None,
        })
        return

    metrics = extract_is_metrics(final)

    sharpe   = float(metrics["sharpe"]   or 0)
    fitness  = float(metrics["fitness"]  or 0)
    turnover = float(metrics["turnover"] or 0)

    passed = passes_thresholds(sharpe, fitness, turnover)
    status = "passed" if passed else "simulated"

    print(f"    Sharpe:   {metrics['sharpe']}")
    print(f"    Fitness:  {metrics['fitness']}")
    print(f"    Turnover: {metrics['turnover']}")
    print(f"    IS Pass:  {'✓ YES' if passed else '✗ NO'}")

    save_result({
        "id":           alpha_id,
        "wq_id":        wq_id,
        "status":       status,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
        **metrics,
    })


def simulate_all(alpha_map: dict[str, str]) -> None:
    """
    Simulate multiple alphas sequentially.
    alpha_map: { alpha_id: alpha_path }
    Example: { "data_01": "alphas/data/data_01.py" }
    """
    for alpha_id, alpha_path in alpha_map.items():
        simulate_alpha(alpha_id, alpha_path)
        time.sleep(2)