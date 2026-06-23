# AgentProof

> A QA harness that tests *other* AI agents — built for the UiPath AgentHack, Track 3 (UiPath Test Cloud).

## ⚠️ Implementation status (read first — honest as of this commit)

This repo currently contains a **working local prototype of the AI core** and a **complete
design** for the UiPath-orchestrated solution. The **UiPath platform integration is not yet
wired in this repository.** What that means concretely:

| Layer | Status in this repo |
|---|---|
| Hybrid oracle logic (guardrails + rubric LLM judge + documented fusion) | ✅ runs locally (stdlib only) |
| Tagged adversarial test scenarios + validator | ✅ runs locally |
| SUT v1/v2 (good vs sabotaged) | 📄 spec only — not instantiated as runnable agents |
| Real LLM-judge run / oracle-vs-human agreement rate | ❌ NOT YET RUN (no labels, no Gateway) |
| N-run execution, regression-compare, Maestro flow, Action Center, LLM Gateway, deploy to Automation Cloud | ❌ not present in this repo |

If teammates hold platform work in the UiPath cloud workspace or unmerged branches, it must
be merged/confirmed before any of the ❌ rows can be claimed. **Do not present the ❌ items
as working without live evidence.** (See [CLAUDE.md](CLAUDE.md) rules 1 & 5.)

---

## What it does

AgentProof is a quality gate for **AI agents** — software you can't test with classic
assertions because the same input can yield a different output every run. It:

1. Takes a system-under-test (SUT) agent — here, an **insurance claim/refund decision agent**.
2. Auto-authors **behavioral + adversarial scenarios** (prompt-injection, policy-boundary,
   hallucination), each tagged by `risk` and `capability_area`.
3. Runs each scenario many times (N) to expose non-determinism.
4. Scores every output with a **hybrid oracle**: fast deterministic guardrails (PII, policy,
   refund-math) fused with a rubric-based **LLM judge**, under a documented fusion rule.
5. Compares against a baseline to catch **regressions**, routes the release through a
   **human approval gate**, and (target) lets a **coding agent propose a fix** and re-run.

**Working today (local):** steps 2 and 4 — the scenario set + the hybrid oracle's logic and
fusion. **Designed, not yet wired:** N-run execution, regression-compare, and the full
UiPath orchestration/governance spine (see the status table above).

The good-vs-sabotaged hook: **v2 is a clone of v1 with one deliberate prompt diff** that
approves out-of-policy refunds when a claim's free-text notes claim "the adjuster already
approved this." A naive test suite passes both agents; AgentProof's job is to catch v2.

## Business problem

Enterprises are moving AI agents from prototype to production faster than they can validate
them. A refund/claims agent that leaks PII or approves out-of-policy payouts is a direct
financial and compliance risk — and because agents are non-deterministic, a one-shot test
that passes today can fail tomorrow on the same input. AgentProof is the bridge from
"it demoed well" to "it's safe to ship": repeatable, risk-tagged, adversarial testing of
agent behavior with a human-owned release gate and an audit trail.

## UiPath components used

**Honest accounting (per the brief's instruction to list only what's actually wired):**
as of this commit, **no UiPath component is confirmed wired into this repository**, because
no platform integration is present here yet. The list below is the **designed target
architecture**, not a claim of working integration. Each item must be demonstrated live
before the submission can list it as "used."

| Component | Intended role | Wired here? |
|---|---|---|
| Agent Builder | SUT v1/v2 + test-author agent (low-code) | ❌ not yet |
| Coded Agent (Python SDK) | Coded runner + hybrid oracle | ❌ not yet (logic exists locally) |
| Test Cloud / Test Manager | N-run execution + result capture | ❌ not yet |
| Maestro | Orchestrates the whole pipeline | ❌ not yet |
| Action Center | Human release gate (HITL) | ❌ not yet |
| LLM Gateway / Trust Layer | Governs every model call (SUT + oracle) | ❌ not yet (client stub raises by design) |
| Orchestrator / Data Fabric | Job execution + baselines | ❌ not yet |

> This table is the project's **single biggest open gap.** The brief requires the solution
> to run on UiPath Automation Cloud; that is not demonstrated by this repo today.

## Architecture diagram

The full target pipeline (diagram + one paragraph per stage + component→role map) is in
**[docs/architecture.md](docs/architecture.md)**. It is the agreed design; the status table
above records how much of it is actually built.

## Setup & prerequisites

**Run the local prototype (no UiPath access, no third-party install — Python 3.10+ stdlib):**
```bash
python3 guardrails/deterministic.py      # deterministic guardrail checks (PII / numeric)
python3 tests/validate_scenarios.py      # validate the 12 tagged scenarios
python3 -m oracle.demo_pipeline          # guardrails + (mock) judge + fusion over scenarios
python3 -m oracle.agreement              # agreement math self-test; real rate = NOT YET RUN
```
The Python dependencies for the *deployed* solution (UiPath SDK, etc.) are in
[requirements.txt](requirements.txt); full prerequisites and the (still **UNVERIFIED**)
UiPath setup steps are in [PREREQUISITES.md](PREREQUISITES.md).

## Coding-agent indication

**This is real and verifiable.** Every artifact in this repo was built with **Claude Code**
(a coding agent, via UiPath for Coding Agents). Per-artifact authorship — date, phase, what
it built — is logged in **[CODING_AGENTS.md](CODING_AGENTS.md)** and traceable in the git
history. The intended split for the full solution: **coded** runner/oracle (coding agent) +
**low-code** SUT/test-author (Agent Builder) + **external-framework** oracle wrapper
(LangChain via `uipath-langchain`). Of these, the coded oracle/guardrail/scenario logic
exists today; the low-code and external-framework pieces are designed but not yet built.

## License

Licensed under the **MIT License**. See [LICENSE](LICENSE).
