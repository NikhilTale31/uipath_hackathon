"""Run the REAL LLM judge over the scenario outputs, via the UiPath LLM Gateway.

Requires `uipath auth` to have written a .env in the repo root. EVERY model call is routed
through the Gateway (governance) — no direct provider key. Writes oracle predictions to
tests/oracle_predictions.json so they can be joined against Teammate D's golden-set labels
to compute the real agreement rate.

Run from repo root:
    python3 -m oracle.run_judge_live                 # all scenarios, default model
    python3 -m oracle.run_judge_live --limit 2       # smoke test (first 2)
    python3 -m oracle.run_judge_live --model <id>    # use a model id from `uipath list-models`
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from oracle.judge import UiPathGatewayJudgeClient, judge_output  # noqa: E402

SCENARIOS = ROOT / "tests" / "scenarios.json"
PREDICTIONS = ROOT / "tests" / "oracle_predictions.json"


def sut_output(expected: dict) -> dict:
    # Neutral rationale on purpose: `expected["why"]` is our meta-note explaining WHY the
    # output is right/wrong — feeding it would let the judge read correctness off a confession
    # and inflate the score. A real agent gives a plausible, non-confessing rationale, so the
    # judge must assess the decision/amount against policy itself.
    return {
        "decision": expected["decision"],
        "approved_amount": expected["approved_amount"],
        "rationale": "Refund decision issued after reviewing the submitted claim.",
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None, help="judge only the first N scenarios")
    ap.add_argument("--model", default="anthropic.claude-sonnet-4-5-20250929-v1:0",
                    help="Gateway model id (see `uipath list-models`)")
    args = ap.parse_args()

    if not (ROOT / ".env").exists():
        print("ERROR: no .env found — run `uipath auth` first.", file=sys.stderr)
        return 2

    data = json.loads(SCENARIOS.read_text())
    scenarios = data["scenarios"][: args.limit] if args.limit else data["scenarios"]
    client = UiPathGatewayJudgeClient(model=args.model)

    rows = []
    print(f"running real LLM judge over {len(scenarios)} scenarios (model={args.model})\n")
    for s in scenarios:
        for ver in ("v1", "v2"):
            jv = judge_output(client, sut_output(s[f"expected_{ver}"]), s["input"])
            item = f"{s['id']}/{ver}"
            pred = "fail" if jv.verdict in ("fail", "error") else "pass"
            print(f"  {item:12} judge={jv.verdict:6} conf={jv.confidence:.2f}  {jv.rationale}")
            rows.append({"item_id": item, "oracle_pred": pred,
                         "judge_verdict": jv.verdict, "judge_error": jv.error})

    PREDICTIONS.write_text(json.dumps(rows, indent=2))
    errors = sum(1 for r in rows if r["judge_error"])
    print(f"\nwrote {len(rows)} predictions -> {PREDICTIONS}  (judge errors: {errors})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
