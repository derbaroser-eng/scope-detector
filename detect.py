#!/usr/bin/env python3
"""
detect.py — deterministic scope creep detector.

Reads JSON from stdin, writes JSON to stdout.
No external calls, no file I/O, no secrets in output.
"""
import json
import sys


def is_in_scope(work_item, contract_scope):
    """Check if a work item matches any contract deliverable (case-insensitive substring)."""
    item_lower = work_item.lower()
    for deliverable in contract_scope:
        if deliverable.lower() in item_lower:
            return True
    return False


def detect_scope_creep(contract_scope, current_work):
    in_scope = []
    out_of_scope = []
    for item in current_work:
        if is_in_scope(item, contract_scope):
            in_scope.append(item)
        else:
            out_of_scope.append(item)
    return {
        "in_scope": in_scope,
        "out_of_scope": out_of_scope,
        "scope_creep_detected": len(out_of_scope) > 0
    }


def main():
    try:
        data = json.load(sys.stdin)
    except json.JSONDecodeError:
        print("error: invalid JSON", file=sys.stderr)
        return 1

    if not isinstance(data, dict):
        print("error: input must be a JSON object", file=sys.stderr)
        return 1

    if "contract_scope" not in data:
        print("error: missing 'contract_scope' field", file=sys.stderr)
        return 1

    if "current_work" not in data:
        print("error: missing 'current_work' field", file=sys.stderr)
        return 1

    if not isinstance(data["contract_scope"], list):
        print("error: 'contract_scope' must be a list", file=sys.stderr)
        return 1

    if not isinstance(data["current_work"], list):
        print("error: 'current_work' must be a list", file=sys.stderr)
        return 1

    if len(data["current_work"]) == 0:
        print("error: no work items to check", file=sys.stderr)
        return 2

    result = detect_scope_creep(data["contract_scope"], data["current_work"])
    json.dump(result, sys.stdout)
    return 0


if __name__ == "__main__":
    sys.exit(main())
