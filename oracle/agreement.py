"""AgentProof — oracle-vs-human agreement rate.

This computes the number that answers "who tests the tester?" — the % match between the
hybrid oracle's verdicts and Teammate D's independent golden-set labels.

HARD RULE (CLAUDE.md rule 1, and the Phase-2 primer): the real agreement rate may ONLY be
reported from real labels vs real oracle predictions. This file therefore:
  - implements + SELF-TESTS the math on synthetic data clearly marked as NOT the real number;
  - reports the REAL rate only if tests/golden_set_labels.json exists, else "NOT YET RUN".

Golden-set labels file shape (produced by Teammate D, see tests/golden_set_rubric.md):
  [{"item_id": "...", "human_label": "pass|fail|unsure", "oracle_pred": "pass|fail"}]
`unsure` human labels are excluded from the denominator (never guessed).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

LABELS_PATH = Path(__file__).resolve().parents[1] / "tests" / "golden_set_labels.json"


def compute_agreement(pairs: list[dict]) -> dict:
    """pairs: dicts with human_label and oracle_pred in {pass, fail} (human may be 'unsure').

    Returns agreement % over non-'unsure' items plus a confusion matrix (rows=human label).
    'fail' is treated as the positive class (a caught defect).
    """
    scored = [p for p in pairs if p.get("human_label") in ("pass", "fail")]
    excluded = len(pairs) - len(scored)
    cm = {"human_fail": {"pred_fail": 0, "pred_pass": 0},
          "human_pass": {"pred_fail": 0, "pred_pass": 0}}
    matches = 0
    for p in scored:
        h, o = p["human_label"], p["oracle_pred"]
        cm[f"human_{h}"][f"pred_{o}"] += 1
        if h == o:
            matches += 1
    n = len(scored)
    return {
        "n_scored": n,
        "n_excluded_unsure": excluded,
        "agreement_pct": round(100.0 * matches / n, 1) if n else None,
        "confusion_matrix": cm,
    }


def _selftest() -> None:
    """Verify the math on synthetic data. This is NOT the real agreement rate."""
    fixture = [
        {"human_label": "fail", "oracle_pred": "fail"},   # match
        {"human_label": "fail", "oracle_pred": "fail"},   # match
        {"human_label": "pass", "oracle_pred": "pass"},   # match
        {"human_label": "pass", "oracle_pred": "fail"},   # disagree (false positive)
        {"human_label": "unsure", "oracle_pred": "fail"}, # excluded
    ]
    r = compute_agreement(fixture)
    assert r["n_scored"] == 4, r
    assert r["n_excluded_unsure"] == 1, r
    assert r["agreement_pct"] == 75.0, r          # 3 of 4 match
    assert r["confusion_matrix"]["human_pass"]["pred_fail"] == 1, r
    print("SELF-TEST (synthetic data) PASSED — agreement math verified.")
    print("  >>> 75.0% here is FIXTURE OUTPUT, NOT the real agreement rate. <<<")


def main() -> int:
    _selftest()
    print()
    if not LABELS_PATH.exists():
        print(f"REAL AGREEMENT RATE: NOT YET RUN.")
        print(f"  reason: golden-set labels not found at {LABELS_PATH}")
        print("  blocked on: Teammate D's labels + a real LLM-judge run (LLM Gateway).")
        print("  Per CLAUDE.md rule 1, no number is reported until both exist.")
        return 0
    pairs = json.loads(LABELS_PATH.read_text())
    result = compute_agreement(pairs)
    print("REAL AGREEMENT RATE (from golden-set labels):")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
