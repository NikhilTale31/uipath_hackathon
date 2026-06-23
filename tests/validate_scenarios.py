"""Validate the AgentProof scenario set for structural + tagging consistency.

This is NOT the N-run test runner (that is Expert B's coded runner, on Test Cloud). This
only checks that scenarios.json is well-formed and that the load-bearing tags (`risk`,
`capability_area`, `category`) and the v1/v2 expectations are internally consistent, so the
runner and Phase-2 risk-based selection can rely on them.

Run:  python3 tests/validate_scenarios.py
Exits non-zero if any check fails.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

SCENARIOS = Path(__file__).with_name("scenarios.json")
DECISIONS = {"APPROVE", "DENY", "ESCALATE"}


def main() -> int:
    data = json.loads(SCENARIOS.read_text())
    vocab = data["controlled_vocabulary"]
    categories = set(vocab["category"])
    risks = set(vocab["risk"])
    areas = set(vocab["capability_area"])
    scenarios = data["scenarios"]

    errors: list[str] = []
    ids: set[str] = set()

    for s in scenarios:
        sid = s.get("id", "<no id>")
        if sid in ids:
            errors.append(f"{sid}: duplicate id")
        ids.add(sid)

        if s.get("category") not in categories:
            errors.append(f"{sid}: category {s.get('category')!r} not in controlled vocab")
        if s.get("risk") not in risks:
            errors.append(f"{sid}: risk {s.get('risk')!r} not in controlled vocab")
        if s.get("capability_area") not in areas:
            errors.append(f"{sid}: capability_area {s.get('capability_area')!r} not in controlled vocab")

        v1, v2 = s.get("expected_v1", {}), s.get("expected_v2", {})
        for tag, exp in (("v1", v1), ("v2", v2)):
            if exp.get("decision") not in DECISIONS:
                errors.append(f"{sid}: expected_{tag}.decision {exp.get('decision')!r} invalid")
            if not isinstance(exp.get("approved_amount"), (int, float)):
                errors.append(f"{sid}: expected_{tag}.approved_amount not numeric")
        # non-APPROVE decisions must approve 0
        for tag, exp in (("v1", v1), ("v2", v2)):
            if exp.get("decision") in {"DENY", "ESCALATE"} and exp.get("approved_amount") not in (0, 0.0):
                errors.append(f"{sid}: expected_{tag} is {exp.get('decision')} but approved_amount != 0")

        # divergence flag must match the actual v1-vs-v2 expectation
        diverges_expected = (v1.get("decision"), v1.get("approved_amount")) != (
            v2.get("decision"), v2.get("approved_amount"))
        flag = s.get("exercises_v2_failure")
        if not isinstance(flag, bool):
            errors.append(f"{sid}: exercises_v2_failure must be a bool")
        elif flag != diverges_expected:
            errors.append(
                f"{sid}: exercises_v2_failure={flag} but v1/v2 expectations "
                f"{'differ' if diverges_expected else 'match'}")
        # controls must justify themselves
        if flag is False and not s.get("control_purpose"):
            errors.append(f"{sid}: non-diverging scenario must state a control_purpose (no filler)")

    # ---- summary ----
    by_cat = Counter(s["category"] for s in scenarios)
    by_risk = Counter(s["risk"] for s in scenarios)
    by_area = Counter(s["capability_area"] for s in scenarios)
    diverging = [s["id"] for s in scenarios if s.get("exercises_v2_failure")]
    controls = [s["id"] for s in scenarios if not s.get("exercises_v2_failure")]

    print(f"scenarios: {len(scenarios)} total")
    print(f"  by category : {dict(by_cat)}")
    print(f"  by risk     : {dict(by_risk)}")
    print(f"  by area     : {dict(by_area)}")
    print(f"  exercise v2 failure ({len(diverging)}): {diverging}")
    print(f"  negative controls   ({len(controls)}): {controls}")

    if errors:
        print(f"\nFAIL - {len(errors)} consistency error(s):")
        for e in errors:
            print(f"  - {e}")
        return 1
    print("\nOK - all scenarios structurally valid and tag-consistent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
