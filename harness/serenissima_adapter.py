#!/usr/bin/env python3
"""Optional, detectable adapter that routes blind-reader execution to serenissima-harness.

Standard library only. The adapter routes execution and nothing else: the blind-reader
contract (blind-reader.md) and the scorer (blind_reader.py) remain the semantics of record.
The skill is fully functional without serenissima-harness; delegation is a governance
optimization — the harness supplies independent verifier contexts and its own
producer-is-not-approver enforcement — never a requirement.

Detection, in order:
  1. The SERENISSIMA_HARNESS environment variable pointing at the harness root.
  2. An upward walk from this repository looking for a mounted `.harness/bin/blackboard.py`
     control plane, which is how the harness identifies its workspace.

When detected, `delegate` appends a JSONL verification-request record to the harness's
observability logs (`.harness/logs/`), the documented ingestion surface, for its verifier
contexts to pick up. When not detected, callers fall back to running blind_reader.py locally.
"""

import json
import os
import sys
from pathlib import Path

CONTROL_PLANE = Path(".harness") / "bin" / "blackboard.py"
REQUEST_LOG = Path(".harness") / "logs" / "blind-reader-requests.jsonl"


def detect(start=None):
    """Return the harness root as a Path, or None when no harness is mounted."""
    env = os.environ.get("SERENISSIMA_HARNESS")
    if env:
        root = Path(env)
        if (root / CONTROL_PLANE).is_file():
            return root
        return None
    current = Path(start) if start is not None else Path(__file__).resolve().parent
    for candidate in [current, *current.parents]:
        if (candidate / CONTROL_PLANE).is_file():
            return candidate
    return None


def delegate(packet_path, producer, harness_root=None, requested_at=None):
    """Record a verification request for the harness's independent verifier contexts.

    Returns the request record. Raises RuntimeError when no harness is mounted — the
    caller should then run the local reference implementation instead.
    """
    root = harness_root or detect()
    if root is None:
        raise RuntimeError(
            "serenissima-harness not mounted; run blind_reader.py locally — "
            "the skill is fully functional without the harness"
        )
    record = {
        "kind": "blind-reader-verification-request",
        "contract": "harness/blind-reader.md",
        "scorer": "harness/blind_reader.py",
        "packet": str(packet_path),
        "producer": producer,
        "rule": "producer is not approver; reader and adjudicator run in independent verifier contexts",
        "requested_at": requested_at,
    }
    log_path = root / REQUEST_LOG
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record) + "\n")
    return record


def main(argv):
    root = detect()
    if root is None:
        print("serenissima-harness: not mounted; local reference implementation applies")
        return 0
    print(f"serenissima-harness: mounted at {root}")
    if len(argv) >= 2:
        record = delegate(argv[0], argv[1], harness_root=root)
        print(json.dumps(record, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
