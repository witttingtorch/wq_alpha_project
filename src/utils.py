import os
import time
import logging
from dotenv import load_dotenv

load_dotenv()

# ── Logging setup ──────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


# ── Environment helpers ────────────────────────────────────────────────────────
def get_credentials() -> tuple[str, str]:
    """Load WQ username and password from .env file."""
    username = os.getenv("WQ_USERNAME")
    password = os.getenv("WQ_PASSWORD")
    if not username or not password:
        raise EnvironmentError(
            "WQ_USERNAME and WQ_PASSWORD must be set in your .env file."
        )
    return username, password


# ── Retry logic ────────────────────────────────────────────────────────────────
def retry(func, retries: int = 3, delay: float = 2.0, backoff: float = 2.0):
    """
    Retry a function on failure with exponential backoff.

    Args:
        func:    A callable (no-argument lambda or partial).
        retries: Max number of attempts.
        delay:   Initial wait time in seconds.
        backoff: Multiplier applied to delay after each failure.

    Example:
        result = retry(lambda: simulate_alpha(payload))
    """
    attempt = 0
    current_delay = delay
    while attempt < retries:
        try:
            return func()
        except Exception as e:
            attempt += 1
            if attempt == retries:
                logger.error(f"All {retries} attempts failed. Last error: {e}")
                raise
            logger.warning(f"Attempt {attempt} failed: {e}. Retrying in {current_delay}s...")
            time.sleep(current_delay)
            current_delay *= backoff


# ── Alpha threshold checks ─────────────────────────────────────────────────────
THRESHOLDS = {
    "sharpe":   1.25,
    "fitness":  1.0,
    "turnover_min": 0.01,
    "turnover_max": 0.70,
}

def passes_thresholds(sharpe: float, fitness: float, turnover: float) -> bool:
    """
    Check if an alpha meets WorldQuant BRAIN's minimum submission criteria.

    Criteria:
        - Sharpe  > 1.25
        - Fitness > 1.0
        - Turnover between 1% and 70%
    """
    checks = {
        "sharpe":        sharpe   >  THRESHOLDS["sharpe"],
        "fitness":       fitness  >  THRESHOLDS["fitness"],
        "turnover_min":  turnover >= THRESHOLDS["turnover_min"],
        "turnover_max":  turnover <= THRESHOLDS["turnover_max"],
    }
    failed = [k for k, v in checks.items() if not v]
    if failed:
        logger.warning(f"Alpha failed thresholds: {failed}")
        return False
    return True


# ── Alpha loader ───────────────────────────────────────────────────────────────
import json
from pathlib import Path

def load_alpha_txt(filepath: str) -> str:
    """Read a plain Fast Expression from a .txt file."""
    return Path(filepath).read_text().strip()

def load_alpha_json(filepath: str) -> dict:
    """Load an alpha config from a .json file."""
    with open(filepath) as f:
        return json.load(f)

def load_alpha_py(filepath: str) -> dict:
    """
    Load an alpha dict from a .py file.
    The file must define a top-level variable named `alpha`.
    """
    namespace: dict[str, object] = {}
    exec(Path(filepath).read_text(), namespace)
    if "alpha" not in namespace:
        raise ValueError(f"No `alpha` dict found in {filepath}")
    return namespace["alpha"]  # type: ignore[return-value]

def load_all_alphas(alphas_dir: str = "alphas") -> list[dict]:
    """
    Walk the alphas/ directory and load all .py alpha files.
    Returns a list of alpha dicts ready to send to the BRAIN API.
    """
    alphas = []
    base = Path(alphas_dir)
    for py_file in sorted(base.rglob("*.py")):
        try:
            alpha = load_alpha_py(str(py_file))
            alpha["_source"] = str(py_file)
            alphas.append(alpha)
            logger.info(f"Loaded alpha: {py_file}")
        except Exception as e:
            logger.warning(f"Skipping {py_file}: {e}")
    return alphas
