#!/usr/bin/env python3
"""
test_scope_detector.py — failing tests for scope-detector.

Run: python workspace/products/scope-detector/test_scope_detector.py
"""
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
SCRIPT = HERE / "detect.py"

results: list[tuple[str, bool, str]] = []


def check(name: str, cond: bool, detail: str = "") -> None:
    results.append((name, cond, detail))


def run_detect(payload: dict) -> dict:
    r = subprocess.run(
        [sys.executable, str(SCRIPT)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        timeout=10,
    )
    if r.returncode != 0:
        return {"error": f"exit={r.returncode}", "stderr": r.stderr[:200]}
    try:
        return json.loads(r.stdout)
    except json.JSONDecodeError:
        return {"error": "invalid_json", "stdout": r.stdout[:200]}


def base_payload():
    return {
        "contract_scope": [
            "Design website homepage",
            "Implement contact form",
            "Set up hosting"
        ],
        "current_work": [
            "Design website homepage",
            "Implement contact form",
            "Set up hosting",
            "Add blog section",
            "Create social media graphics"
        ]
    }


# --- test 1: in_scope items ---
out = run_detect(base_payload())
check("in_scope: count", isinstance(out, dict) and len(out.get("in_scope", [])) == 3, str(out)[:100])
if isinstance(out, dict):
    check("in_scope: homepage", "Design website homepage" in out.get("in_scope", []), str(out))
    check("in_scope: contact form", "Implement contact form" in out.get("in_scope", []), str(out))
    check("in_scope: hosting", "Set up hosting" in out.get("in_scope", []), str(out))

# --- test 2: out_of_scope items ---
check("out_of_scope: count", len(out.get("out_of_scope", [])) == 2, str(out))
check("out_of_scope: blog", "Add blog section" in out.get("out_of_scope", []), str(out))
check("out_of_scope: social", "Create social media graphics" in out.get("out_of_scope", []), str(out))

# --- test 3: scope_creep_detected ---
check("scope_creep: true", out.get("scope_creep_detected") is True, str(out))

# --- test 4: no scope creep ---
p = base_payload()
p["current_work"] = [
    "Design website homepage",
    "Implement contact form",
    "Set up hosting"
]
out = run_detect(p)
check("no_creep: scope_creep_detected false", out.get("scope_creep_detected") is False, str(out))
check("no_creep: out_of_scope empty", len(out.get("out_of_scope", [])) == 0, str(out))

# --- test 5: case insensitive matching ---
p = base_payload()
p["current_work"] = ["design website homepage", "IMPLEMENT CONTACT FORM", "Set Up Hosting"]
out = run_detect(p)
check("case_insensitive: all in scope", len(out.get("in_scope", [])) == 3, str(out))
check("case_insensitive: no creep", out.get("scope_creep_detected") is False, str(out))

# --- test 6: substring matching ---
p = base_payload()
p["current_work"] = ["Design website homepage and blog", "Implement contact form", "Set up hosting"]
out = run_detect(p)
check("substring: homepage+blog in scope", "Design website homepage and blog" in out.get("in_scope", []), str(out))

# --- test 7: empty current_work → exit 2 ---
p = base_payload()
p["current_work"] = []
r = subprocess.run(
    [sys.executable, str(SCRIPT)],
    input=json.dumps(p),
    capture_output=True, text=True, timeout=10,
)
check("empty_work: exit 2", r.returncode == 2, f"rc={r.returncode}")

# --- test 8: invalid input (missing contract_scope) ---
r = subprocess.run(
    [sys.executable, str(SCRIPT)],
    input=json.dumps({"current_work": ["test"]}),
    capture_output=True, text=True, timeout=10,
)
check("invalid: exit 1", r.returncode == 1, f"rc={r.returncode}")

# --- test 9: invalid input (missing current_work) ---
r = subprocess.run(
    [sys.executable, str(SCRIPT)],
    input=json.dumps({"contract_scope": ["test"]}),
    capture_output=True, text=True, timeout=10,
)
check("invalid-work: exit 1", r.returncode == 1, f"rc={r.returncode}")

# --- test 10: invalid input (non-list contract_scope) ---
r = subprocess.run(
    [sys.executable, str(SCRIPT)],
    input=json.dumps({"contract_scope": "string", "current_work": ["test"]}),
    capture_output=True, text=True, timeout=10,
)
check("wrongtype: exit 1", r.returncode == 1, f"rc={r.returncode}")

# --- test 11: no secrets in output ---
p = base_payload()
p["current_work"].append("Secret internal task")
out = run_detect(p)
if isinstance(out, dict):
    check("no secrets: secret not in in_scope", "Secret internal task" not in out.get("in_scope", []), str(out))
    check("no secrets: secret in out_of_scope", "Secret internal task" in out.get("out_of_scope", []), str(out))

# --- test 12: deterministic ---
out1 = run_detect(base_payload())
out2 = run_detect(base_payload())
check("deterministic: same output", out1 == out2, f"{out1} vs {out2}")

# --- test 13: all out of scope ---
p = base_payload()
p["current_work"] = ["Completely unrelated task", "Another unrelated task"]
out = run_detect(p)
check("all_out: in_scope empty", len(out.get("in_scope", [])) == 0, str(out))
check("all_out: out_of_scope count", len(out.get("out_of_scope", [])) == 2, str(out))
check("all_out: creep true", out.get("scope_creep_detected") is True, str(out))

# --- report ---
passed = sum(1 for _, ok, _ in results if ok)
failed = [(n, d) for n, ok, d in results if not ok]
print(f"\n{passed}/{len(results)} assertions passed")
if failed:
    print("\nFAILED:")
    for n, d in failed:
        print(f"  {n}  ({d})")
    sys.exit(1)
print("ALL TESTS GREEN")
