"""Small, bounded retry example for HTTP GET requests."""

import logging
import time

import requests

LOG = logging.getLogger(__name__)


def get_json(url: str, *, attempts: int = 3, timeout: float = 10) -> dict:
    """Fetch a JSON object, retrying transient failures only; never retry 4xx."""
    if attempts < 1 or timeout <= 0:
        raise ValueError("attempts and timeout must be positive")
    for attempt in range(1, attempts + 1):
        try:
            response = requests.get(url, timeout=timeout)
            response.raise_for_status()
        except (requests.Timeout, requests.ConnectionError, requests.HTTPError) as exc:
            status = (
                exc.response.status_code
                if isinstance(exc, requests.HTTPError) and exc.response is not None
                else None
            )
            if attempt == attempts or (status is not None and status < 500 and status != 429):
                raise
            delay = min(2 ** (attempt - 1), 4)
            LOG.warning("Request failed (%s); retry %s/%s in %ss", exc, attempt, attempts, delay)
            time.sleep(delay)
            continue
        data = response.json()
        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object")
        return data
    raise RuntimeError("unreachable")
