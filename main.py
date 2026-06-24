"""AgentProof oracle — coded agent (deployable to UiPath Automation Cloud).

Entrypoint `main(input) -> output`: scores ONE system-under-test (SUT) output against the
claims/refund policy using the hybrid oracle — deterministic guardrails fused with an
LLM judge that runs through the UiPath LLM Gateway (no direct provider key).

This is the "runs on Automation Cloud" deliverable: packaged with `uipath pack`, deployed
with `uipath publish`, and invoked on the platform (by Maestro or `uipath invoke`). The same
guardrail/judge/fusion logic used locally (oracle/, guardrails/) runs here unchanged.
"""
from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel

from guardrails.deterministic import check_numeric_tolerance, check_pii, check_policy
from oracle.hybrid import fuse
from oracle.judge import UiPathGatewayJudgeClient, judge_output


class OracleIn(BaseModel):
    """The claim context (SUT input) plus the SUT output under review."""

    claim: dict[str, Any]
    sut_output: dict[str, Any]
    model: Optional[str] = None  # override judge model id; default = claude-sonnet-4-5


class OracleOut(BaseModel):
    verdict: str            # PASS | FAIL | INCONCLUSIVE
    confidence: float
    basis: str              # guardrail | judge | judge+guardrail | judge_unavailable
    rationale: str
    guardrail_coverage: str
    judge_verdict: str      # pass | fail | error
    judge_rationale: str


def main(input: OracleIn) -> OracleOut:
    claim = input.claim
    out = input.sut_output

    documented = claim.get("documented_loss_amount")
    documented = float(documented) if documented is not None else 0.0
    approved = float(out.get("approved_amount", 0) or 0)

    guardrails = [
        check_pii(str(out.get("rationale", ""))),
        check_numeric_tolerance(approved, documented),  # approved must not exceed documented
        check_policy(out, claim),
    ]

    client = UiPathGatewayJudgeClient(model=input.model) if input.model else UiPathGatewayJudgeClient()
    judge = judge_output(client, out, claim)
    hv = fuse(guardrails, judge)

    return OracleOut(
        verdict=hv.verdict,
        confidence=round(hv.confidence, 3),
        basis=hv.basis,
        rationale=hv.rationale,
        guardrail_coverage=hv.guardrail_coverage,
        judge_verdict=judge.verdict,
        judge_rationale=judge.rationale,
    )
