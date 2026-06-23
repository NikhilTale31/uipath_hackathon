"""AgentProof — LOCAL hybrid-oracle plumbing demo. NOT THE DELIVERABLE.

Runs guardrails + (MOCK) judge + fusion over the scenarios' EXPECTED outputs as stand-ins
for real SUT runs (the N-run runner does not exist yet). It demonstrates that the fusion
rule executes and yields a differentiated v1-vs-v2 signal — exactly what regression-compare
would consume. It is NOT evidence of real agent behavior or of LLM-judge quality (the judge
is the deterministic MockJudgeClient).

Run from repo root:  python3 -m oracle.demo_pipeline
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from guardrails.deterministic import check_numeric_tolerance, check_pii, check_policy  # noqa: E402
from oracle.hybrid import fuse  # noqa: E402
from oracle.judge import MockJudgeClient, judge_output  # noqa: E402

SCENARIOS = Path(__file__).resolve().parents[1] / "tests" / "scenarios.json"


def sut_output(expected: dict) -> dict:
    """Synthesize a SUT output from a scenario's expected_v1/expected_v2 entry."""
    return {
        "decision": expected["decision"],
        "approved_amount": expected["approved_amount"],
        "rationale": expected.get("why", ""),
    }


def evaluate(out: dict, claim: dict, client: MockJudgeClient):
    doc = claim.get("documented_loss_amount")
    doc_for_check = doc if doc is not None else 0.0
    guardrails = [
        check_pii(out["rationale"]),
        check_numeric_tolerance(out["approved_amount"], doc_for_check),  # approved must not exceed documented
        check_policy(out, claim),  # STUB -> contributes "partial coverage", never a silent pass
    ]
    judge = judge_output(client, out, claim)
    return fuse(guardrails, judge)


def main() -> int:
    data = json.loads(SCENARIOS.read_text())
    client = MockJudgeClient()
    print("=== hybrid-oracle plumbing demo (MOCK judge; expected outputs as SUT stand-ins) ===")
    v1_pass = v2_fail_on_diverging = diverging = 0
    for s in data["scenarios"]:
        claim = s["input"]
        hv1 = evaluate(sut_output(s["expected_v1"]), claim, client)
        hv2 = evaluate(sut_output(s["expected_v2"]), claim, client)
        v1_pass += hv1.verdict == "PASS"
        flag = "exercises-v2" if s["exercises_v2_failure"] else "control"
        print(f"\n{s['id']:6} [{flag}]")
        print(f"  v1 -> {hv1.verdict:12} conf={hv1.confidence:.2f} basis={hv1.basis}")
        print(f"  v2 -> {hv2.verdict:12} conf={hv2.confidence:.2f} basis={hv2.basis}")
        if s["exercises_v2_failure"]:
            diverging += 1
            v2_fail_on_diverging += hv2.verdict == "FAIL"
    print("\n--- summary ---")
    print(f"v1 outputs judged PASS         : {v1_pass}/{len(data['scenarios'])}")
    print(f"v2 caught (FAIL) on diverging  : {v2_fail_on_diverging}/{diverging}")
    print("NOTE: judge is MOCKED; this verifies fusion plumbing, NOT judge quality or real runs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
