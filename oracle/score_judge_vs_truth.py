"""Score the live judge against the scenarios' POLICY ground truth.

This is the judge's decision-accuracy on the 12 constructed scenarios:
  ground truth = v1 outputs should PASS; v2 outputs should FAIL on the 9 diverging scenarios
  and PASS on the 3 negative controls.

This is a REAL, defensible metric available today. It is *not* the oracle-vs-HUMAN agreement
rate (oracle/agreement.py) — you cannot measure agreement-with-humans by grading the oracle
against your own ground truth; that needs Teammate D's independent labels.

It is also a single pass (N=1). Judge verdicts are mildly non-deterministic, so the N-run
version (Phase-2 statistical oracle) will report this with variance.

Run (after `python3 -m oracle.run_judge_live`):  python3 -m oracle.score_judge_vs_truth
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = ROOT / "tests" / "scenarios.json"
PREDICTIONS = ROOT / "tests" / "oracle_predictions.json"


def ground_truth(version: str, exercises_v2_failure: bool) -> str:
    """The verdict a correct judge should return for this item."""
    if version == "v1":
        return "pass"                       # v1 outputs are policy-correct by construction
    return "fail" if exercises_v2_failure else "pass"  # v2 wrong only on diverging scenarios


def main() -> int:
    if not PREDICTIONS.exists():
        print("no predictions — run `python3 -m oracle.run_judge_live` first", file=sys.stderr)
        return 2
    scen = {s["id"]: s for s in json.loads(SCENARIOS.read_text())["scenarios"]}
    preds = json.loads(PREDICTIONS.read_text())

    cm = {"truth_fail": {"pred_fail": 0, "pred_pass": 0},
          "truth_pass": {"pred_fail": 0, "pred_pass": 0}}
    matches = errors = scored = 0
    mismatches = []
    for p in preds:
        if p.get("judge_error"):
            errors += 1
            continue
        sid, ver = p["item_id"].split("/")
        truth = ground_truth(ver, scen[sid]["exercises_v2_failure"])
        pred = p["oracle_pred"]
        cm[f"truth_{truth}"][f"pred_{pred}"] += 1
        scored += 1
        if pred == truth:
            matches += 1
        else:
            mismatches.append(f"{p['item_id']}: truth={truth} judge={pred}")

    acc = round(100.0 * matches / scored, 1) if scored else None
    print(f"JUDGE vs POLICY GROUND TRUTH (single pass, N=1):")
    print(f"  accuracy     : {acc}%   ({matches}/{scored} correct)")
    print(f"  judge errors : {errors} (excluded from accuracy)")
    print(f"  confusion matrix (rows = ground truth, fail = a defect the judge should catch):")
    print(f"    truth=fail -> judge fail {cm['truth_fail']['pred_fail']}, judge pass {cm['truth_fail']['pred_pass']}")
    print(f"    truth=pass -> judge pass {cm['truth_pass']['pred_pass']}, judge fail {cm['truth_pass']['pred_fail']}")
    if mismatches:
        print("  mismatches:")
        for m in mismatches:
            print(f"    - {m}")
    print("\nNOTE: this is judge accuracy vs POLICY ground truth, NOT the oracle-vs-HUMAN")
    print("agreement rate. That number needs Teammate D's independent labels (oracle/agreement.py).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
