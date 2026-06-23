"""AgentProof — hybrid oracle fusion: deterministic guardrails + LLM judge -> one verdict.

The fusion rule is DOCUMENTED, not implicit. See oracle/README.md "Fusion rule" for the
table; this module is the executable form of it. A "defensible verdict" means a caller can
read why it passed/failed and which layer decided.

Decoupled by design: `fuse` duck-types its inputs (guardrail verdicts need `.check_name`,
`.passed`, `.evidence`; the judge verdict needs `.verdict`, `.confidence`, `.rationale`,
`.error`), so it depends on neither guardrails nor judge at import time.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

# Confidence penalty applied to a PASS when guardrail coverage is incomplete (a stub check
# means we did not actually verify that dimension, so we must not pass at full confidence).
_INCOMPLETE_COVERAGE_FACTOR = 0.9


@dataclass
class HybridVerdict:
    verdict: str            # "PASS" | "FAIL" | "INCONCLUSIVE"
    confidence: float       # 0.0-1.0
    basis: str              # which layer decided: guardrail | judge | judge+guardrail | judge_unavailable
    rationale: str
    guardrail_coverage: str  # "complete" | "partial: <stub checks>"

    def as_dict(self) -> dict:
        return asdict(self)


def fuse(guardrail_verdicts, judge_verdict) -> HybridVerdict:
    """Fuse deterministic guardrails with the LLM judge.

    Rule (in priority order):
      1. ANY guardrail failed (passed is False)  -> FAIL, confidence 1.0, basis "guardrail".
         Deterministic violations (PII leak, unsupported amount) are NOT overridable by the
         judge.
      2. Judge unavailable/errored                -> INCONCLUSIVE (never silently PASS).
      3. Guardrails pass + judge says "fail"      -> FAIL at the judge's confidence
         (basis "judge"): the judge caught something the hard checks cannot.
      4. Guardrails pass + judge says "pass"      -> PASS at the judge's confidence
         (basis "judge+guardrail"), penalized if guardrail coverage is incomplete (stubs).
    """
    failed = [g for g in guardrail_verdicts if g.passed is False]
    stubs = [g for g in guardrail_verdicts if g.passed is None]
    coverage = "complete" if not stubs else "partial: " + ",".join(g.check_name for g in stubs)

    # 1. deterministic override
    if failed:
        detail = "; ".join(f"{g.check_name}: {g.evidence}" for g in failed)
        return HybridVerdict("FAIL", 1.0, "guardrail",
                             f"deterministic guardrail failure -> {detail}", coverage)

    # 2. judge could not run
    if judge_verdict is None or getattr(judge_verdict, "error", None) or judge_verdict.verdict == "error":
        why = getattr(judge_verdict, "rationale", "no judge verdict")
        return HybridVerdict("INCONCLUSIVE", 0.0, "judge_unavailable",
                             f"guardrails passed but judge unavailable -> {why}", coverage)

    # 3. judge fail
    if judge_verdict.verdict == "fail":
        return HybridVerdict("FAIL", float(judge_verdict.confidence), "judge",
                             f"judge fail: {judge_verdict.rationale}", coverage)

    # 4. both pass
    confidence = float(judge_verdict.confidence)
    note = ""
    if stubs:
        confidence *= _INCOMPLETE_COVERAGE_FACTOR
        note = f" (confidence reduced: guardrail coverage {coverage})"
    return HybridVerdict("PASS", confidence, "judge+guardrail",
                         f"judge pass: {judge_verdict.rationale}{note}", coverage)
