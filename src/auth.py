import os
import requests
from dotenv import load_dotenv
from requests.auth import HTTPBasicAuth

load_dotenv()

WQ_BASE_URL = "https://api.worldquantbrain.com"
_session: requests.Session | None = None


def get_session() -> requests.Session:
    global _session

    if _session is not None:
        return _session

    username = os.getenv("WQ_USERNAME")
    password = os.getenv("WQ_PASSWORD")

    if not username or not password:
        raise EnvironmentError(
            "WQ_USERNAME and WQ_PASSWORD must be set in your .env file."
        )

    session = requests.Session()
    
    # Use HTTP Basic Auth instead of JSON payload
    response = session.post(
        f"{WQ_BASE_URL}/authentication",
        auth=HTTPBasicAuth(username, password),  # Basic Auth header
    )

    if response.status_code in (200, 201):  # WQ returns 201 on success
        print(f"[auth] Logged in as {username}")
        _session = session
        return _session
    else:
        raise ConnectionError(
            f"[auth] Login failed ({response.status_code}): {response.text}"
        )


def reset_session() -> None:
    global _session
    _session = None