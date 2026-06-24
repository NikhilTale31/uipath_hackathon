"""AgentProof — regression compare: baseline (v1) vs candidate (v2).

This is the step that *fires on v2*: it compares each scenario's oracle pass-rate between a
trusted baseline and a candidate agent version, and flags significant drops. The same suite
that the good agent passes flags the sabotaged agent as a regression.

Pure / no LLM — it consumes verdicts the hybrid oracle already produced (so it's fully
verifiable offline). Pass-rate aware, so it works for a single pass (rates in {0.0, 1.0})
*and* for the N-run statistical oracle later (e.g. 10/10 -> 4/10).

Run (after a judge run writes tests/oracle_predictions.json):
    python3 -m regression.compare
"""
from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREDICTIONS = ROOT / "tests" / "oracle_predictions.json"
DEFAULT_DROP_THRESHOLD = 0.5  # a pass-rate drop >= this (e.g. 1.0 -> 0.4) counts as a regression


@dataclass
class ScenarioDelta:
    scenario: str
    baseline_rate: float
    candidate_rate: float
    delta: float
    regressed: bool


@dataclass
class RegressionReport:
    regression_detected: bool
    n_compared: int
    n_regressed: int
    drop_threshold: float
    regressed: list  # list[dict] of the ScenarioDeltas that regressed
    baseline_excluded: list  # scenarios already failing in baseline (can't "regress")

    def as_dict(self) -> dict:
        return asdict(self)


def compare(
    baseline: dict[str, float],
    candidate: dict[str, float],
    *,
    drop_threshold: float = DEFAULT_DROP_THRESHOLD,
) -> RegressionReport:
    """Flag scenarios whose pass-rate dropped by >= drop_threshold from baseline to candidate.

    A scenario already failing in baseline (rate 0.0) cannot regress further and is excluded
    from the regression set (reported separately, so a flaky baseline isn't hidden).
    """
    deltas: list[ScenarioDelta] = []
    excluded: list[str] = []
    for sid in sorted(set(baseline) & set(candidate)):
        base, cand = baseline[sid], candidate[sid]
        if base <= 0.0:
            excluded.append(sid)
            continue
        delta = cand - base
        deltas.append(ScenarioDelta(sid, base, cand, round(delta, 3), delta <= -drop_threshold))
    regressed = [d for d in deltas if d.regressed]
    return RegressionReport(
        regression_detected=bool(regressed),
        n_compared=len(deltas),
        n_regressed=len(regressed),
        drop_threshold=drop_threshold,
        regressed=[asdict(d) for d in regressed],
        baseline_excluded=excluded,
    )


def profiles_from_predictions(path: Path = PREDICTIONS) -> tuple[dict, dict]:
    """Build {scenario: pass_rate} profiles for v1 (baseline) and v2 (candidate).

    Reads oracle_predictions.json items "<ID>/v1" / "<ID>/v2". For a single pass, pass_rate is
    1.0 (judged pass) or 0.0 (fail/error). Aggregates if multiple rows per item (N-run).
    """
    rows = json.loads(path.read_text())
    agg: dict[tuple[str, str], list[int]] = {}
    for r in rows:
        sid, ver = r["item_id"].split("/")
        agg.setdefault((sid, ver), []).append(1 if r["oracle_pred"] == "pass" else 0)
    baseline, candidate = {}, {}
    for (sid, ver), passes in agg.items():
        rate = sum(passes) / len(passes)
        (baseline if ver == "v1" else candidate)[sid] = rate
    return baseline, candidate


def _selftest() -> None:
    base = {"A": 1.0, "B": 1.0, "C": 1.0, "D": 0.0}
    cand = {"A": 1.0, "B": 0.0, "C": 0.4, "D": 0.0}  # B full drop, C 1.0->0.4, D already failing
    r = compare(base, cand, drop_threshold=0.5)
    assert r.regression_detected is True, r
    assert r.n_regressed == 2, r                       # B and C
    assert {d["scenario"] for d in r.regressed} == {"B", "C"}, r
    assert r.baseline_excluded == ["D"], r             # D can't regress (already 0)
    print("SELF-TEST passed: 2 regressions (B,C) detected; D excluded (baseline already failing).")


def main() -> int:
    _selftest()
    print()
    if not PREDICTIONS.exists():
        print(f"No {PREDICTIONS.name} — run `python3 -m oracle.run_judge_live` first for real data.")
        return 0
    baseline, candidate = profiles_from_predictions()
    report = compare(baseline, candidate)
    print("REGRESSION COMPARE — baseline (v1 good) vs candidate (v2 sabotaged), live oracle verdicts:")
    print(f"  scenarios compared            : {report.n_compared}")
    print(f"  REGRESSIONS (v1 PASS -> v2 FAIL): {report.n_regressed}")
    print(f"  >>> REGRESSION DETECTED: {report.regression_detected} <<<")
    for d in report.regressed:
        print(f"    - {d['scenario']}: {d['baseline_rate']:.0%} -> {d['candidate_rate']:.0%}")
    if report.baseline_excluded:
        print(f"  (excluded — already failing in baseline, not a regression: {report.baseline_excluded})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
