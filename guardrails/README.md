# Deterministic guardrails

The fast, explainable layer of the hybrid oracle (see
[docs/architecture.md](../docs/architecture.md), stage 4). Each check returns a structured
`Verdict{check_name, passed, evidence}`.

> **LOCAL STUB — NOT THE DELIVERABLE.** In the shipped solution these checks run inside the
> coded oracle on UiPath Automation Cloud, invoked by Maestro. [deterministic.py](deterministic.py)
> is the local interface + reference impl so the harness can be built while Labs access is pending.

**Ownership:** Teammate D owns the production guardrail logic. This file (authored in the
AI/strategy lane) provides the **agreed interface** + reference impls for the two pure
checks so both lanes code against a stable contract.

| Check | Status | Owner / note |
|---|---|---|
| `check_pii` | reference impl (runs) | D may harden (e.g. Presidio + spaCy, see PREREQUISITES.md §C) |
| `check_numeric_tolerance` | reference impl (runs) | pure arithmetic; mirrors SUT policy rule P3 |
| `check_policy` | **STUB** (`passed=None`) | **D to implement** — policy-consistency vs coverage/threshold |

Run the reference checks:
```bash
python3 guardrails/deterministic.py
```
