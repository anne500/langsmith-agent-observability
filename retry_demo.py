"""Bounded retries for a read-only synthetic CI lookup, with traced attempts."""

from time import sleep
from typing import Literal

from langsmith import traceable

MAX_ATTEMPTS = 3  # Initial call plus at most two retries.
BACKOFF_SECONDS = (0.5, 1.0)
LOG_LINE = "ERROR [signing] Signing certificate expired."


class TransientLookupError(RuntimeError):
    """A simulated temporary lookup failure, eligible for retry."""


@traceable(name="ci_lookup_attempt", run_type="tool")
def lookup_attempt(mode: str, attempt: int) -> str:
    """Transient mode fails once; persistent mode fails on every attempt."""
    if mode not in ("transient", "persistent"):
        raise ValueError("mode must be transient or persistent")
    if mode == "persistent" or attempt == 1:
        raise TransientLookupError("Simulated temporary CI evidence service failure")
    return LOG_LINE


def retry_lookup(mode: Literal["transient", "persistent"]) -> dict:
    """Retry only TransientLookupError. Never retry model calls or other tools."""
    if mode not in ("transient", "persistent"):
        raise ValueError("mode must be transient or persistent")
    history = []
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            evidence = lookup_attempt(mode, attempt)
        except TransientLookupError as error:
            history.append({"attempt": attempt, "status": "error", "error": str(error)})
            print(f"[retry] attempt {attempt}/{MAX_ATTEMPTS} failed: {error}")
            if attempt < MAX_ATTEMPTS:
                delay = BACKOFF_SECONDS[attempt - 1]
                print(f"[retry] waiting {delay:.1f}s before retry")
                sleep(delay)
            continue
        history.append({"attempt": attempt, "status": "success"})
        print(f"[retry] attempt {attempt}/{MAX_ATTEMPTS} succeeded")
        return {"status": "recovered", "mode": mode, "attempts": attempt,
                "build_id": "MAPLE-207", "evidence": evidence, "history": history}

    print(f"[retry] stopped after {MAX_ATTEMPTS} attempts; insufficient evidence")
    return {"status": "exhausted", "mode": mode, "attempts": MAX_ATTEMPTS,
            "build_id": "MAPLE-207", "evidence": None, "history": history,
            "message": "Insufficient evidence to determine the cause; retry limit reached."}


@traceable(name="automatic-retry-demo", tags=["project-6", "automatic-retry"])
def run_retry_demo(mode: Literal["transient", "persistent"]) -> dict:
    """Run the same retry implementation directly, without a model or Ollama."""
    return retry_lookup(mode)


if __name__ == "__main__":
    import argparse
    import json
    from langsmith import Client, tracing_context

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["transient", "persistent"])
    args = parser.parse_args()
    client = Client()
    try:
        with tracing_context(client=client):
            print(json.dumps(run_retry_demo(args.mode), indent=2))
    finally:
        client.flush()
