"""Compute the real oracle-vs-human agreement from the golden-set labels.

Reads golden_set/labels.csv (your PASS/FAIL/UNSURE) + golden_set/_key.json, writes
tests/golden_set_labels.json, then computes the agreement rate + confusion matrix.
Run:  python3 -m golden_set.score
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from oracle.agreement import compute_agreement  # noqa: E402

GS = ROOT / "golden_set"


def main() -> int:
    key = json.loads((GS / "_key.json").read_text())
    pairs, unlabeled = [], 0
    with (GS / "labels.csv").open() as fh:
        for row in csv.DictReader(fh):
            label = (row.get("your_label") or "").strip().lower()
            if label not in ("pass", "fail", "unsure"):
                unlabeled += 1
                continue
            k = key[row["item"]]
            pairs.append({"item_id": k["item_id"], "human_label": label, "oracle_pred": k["oracle_pred"]})

    (ROOT / "tests" / "golden_set_labels.json").write_text(json.dumps(pairs, indent=2))
    if unlabeled:
        print(f"NOTE: {unlabeled} item(s) not yet labeled (skipped).")
    if not pairs:
        print("No labels yet — fill golden_set/labels.csv (your_label column) first.")
        return 1

    result = compute_agreement(pairs)
    print("ORACLE-vs-HUMAN AGREEMENT (golden set, builder-labeled blind):")
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
