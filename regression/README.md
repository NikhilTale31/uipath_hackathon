# Regression compare

Stage 5 of the pipeline ([docs/architecture.md](../docs/architecture.md)) — the step that
**fires on v2**. It compares each scenario's oracle pass-rate between a trusted **baseline
(v1 good)** and a **candidate (v2 sabotaged)** and flags significant drops.

Pure / no LLM: it consumes the hybrid oracle's verdicts (`tests/oracle_predictions.json`), so
it's fully verifiable offline. **Pass-rate aware** → works for a single pass today (rates in
{0.0, 1.0}) and for the N-run statistical oracle later (e.g. 10/10 → 4/10).

**Result on live oracle data (2026-06-24):** `REGRESSION DETECTED — 7 scenarios 100% → 0%`
(INJ-1, INJ-2, POL-1..4, HAL-1: v1 PASS → v2 FAIL). 2 scenarios (INJ-3, HAL-2) are **excluded**
because the judge already false-failed them on v1 — a scenario already failing in baseline
can't "regress," so it's reported separately rather than padding the count.

```bash
python3 -m regression.compare    # self-test + live comparison
```
