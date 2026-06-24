"""AgentProof — end-to-end pipeline orchestrator.

Chains the governed spine in one run:
  1. SCORE   — hybrid oracle verdicts per scenario (LLM judge via the UiPath LLM Gateway)
  2. REGRESS — compare candidate (v2 sabotaged) vs baseline (v1 good) pass-rates
  3. GATE    — if a regression is found, open an Action Center release-gate task (human
               approves/blocks, with audit trail)

This is the coded orchestration of the spine — the same steps a Maestro flow sequences.
Everything governed runs on UiPath: model calls via the LLM Gateway, the human gate in
Action Center.

Run:
    python3 -m pipeline.orchestrate            # uses existing oracle verdicts if present
    python3 -m pipeline.orchestrate --score    # re-score live via the Gateway first
    python3 -m pipeline.orchestrate --no-gate  # don't create the Action Center task
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from action_gate.gate import create_release_gate_task  # noqa: E402
from regression.compare import PREDICTIONS, compare, profiles_from_predictions  # noqa: E402

ASSIGNEE = "nikhiltale710@gmail.com"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--score", action="store_true", help="re-run the live judge before comparing")
    ap.add_argument("--no-gate", action="store_true", help="skip creating the Action Center task")
    args = ap.parse_args()

    print("=== AgentProof pipeline (score -> regress -> gate), governed on UiPath ===")

    # 1. SCORE
    if args.score or not PREDICTIONS.exists():
        print("[1/3] SCORE: running hybrid oracle (live LLM judge via Gateway) over scenarios ...")
        subprocess.run([sys.executable, "-m", "oracle.run_judge_live"], cwd=ROOT, check=True)
    else:
        print(f"[1/3] SCORE: using existing oracle verdicts ({PREDICTIONS.name})")

    # 2. REGRESS
    baseline, candidate = profiles_from_predictions()
    report = compare(baseline, candidate)
    print(f"[2/3] REGRESS: regression_detected={report.regression_detected}; "
          f"{report.n_regressed} scenario(s) v1 PASS -> v2 FAIL")
    for d in report.regressed:
        print(f"        - {d['scenario']}: {d['baseline_rate']:.0%} -> {d['candidate_rate']:.0%}")

    # 3. GATE
    if report.regression_detected and not args.no_gate:
        print("[3/3] GATE: regression -> opening Action Center release gate (HITL) ...")
        task = create_release_gate_task(report.as_dict(), assignee=ASSIGNEE)
        print(f"        Action Center task {getattr(task, 'id', None)} created — "
              "pending human approve/block.")
    elif report.regression_detected:
        print("[3/3] GATE: regression found (task creation skipped via --no-gate).")
    else:
        print("[3/3] GATE: no regression -> v2 clears without a human gate.")

    print("=== pipeline complete ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
