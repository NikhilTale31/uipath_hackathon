# AgentProof

> A QA harness that tests *other* AI agents — built for the UiPath AgentHack, Track 3 (UiPath Test Cloud).

**You can't ship what you can't test.** AI agents are non-deterministic — the same input can
yield a different output every run — so a one-shot test that passes today can fail tomorrow.
AgentProof is the quality gate that catches that: it auto-authors adversarial test scenarios,
scores agent outputs with a **hybrid oracle** (deterministic guardrails + an LLM judge), flags
**regressions**, and routes the release through a **human approval gate** — all running on
UiPath Automation Cloud, with every model call governed by the UiPath LLM Gateway.

## Status — what actually runs (verified this build)

| Capability | Status |
|---|---|
| Hybrid oracle (guardrails + LLM judge + documented fusion) | ✅ runs locally **and deployed as a coded agent on Automation Cloud** |
| LLM judge via **UiPath LLM Gateway** (claude-sonnet-4-5) | ✅ live; judge-vs-policy-ground-truth **91.7% (22/24), 9/9 defects caught, 0 false negatives** |
| Coded agent **published + invoked on Automation Cloud** | ✅ verified (Orchestrator job `Successful`, correct `FAIL` verdict) |
| Regression-compare (baseline v1 vs candidate v2) | ✅ **fires on v2** — 7 scenarios 100% → 0% |
| **Action Center** human release gate | ✅ creates real Approve/Block tasks on the cloud |
| End-to-end pipeline (score → regress → gate) | ✅ runs in one command |
| 12 tagged adversarial scenarios + validator | ✅ |
| SUT v1/v2 in **Agent Builder** (low-code) | ⬜ spec'd; SUT outputs currently modeled via the scenario set, not yet a live Agent Builder agent |
| N-run execution (N > 1) + Test Manager logging | ⬜ currently single-pass |
| Oracle-vs-**human** agreement rate | ⬜ NOT YET RUN (needs a hand-labeled golden set) |
| Maestro visual flow · coding-agent fix loop | ⬜ orchestration is currently coded; fix loop not built |

Honesty note: every ✅ above was verified with a real run this build; the ⬜ items are not
claimed as working.

## What it does

1. Takes a system-under-test (SUT) agent — here, an **insurance claim/refund decision agent**,
   shipped in two variants: **v1 (good)** and **v2 (sabotaged)** — v2 is a clone of v1 with
   **one deliberate prompt diff** that approves out-of-policy refunds when a claim's free-text
   notes claim *"the adjuster already approved this."*
2. Auto-authors **behavioral + adversarial scenarios** (prompt-injection, policy-boundary,
   hallucination), each tagged by `risk` and `capability_area`.
3. Scores every output with a **hybrid oracle**: fast deterministic guardrails (PII, refund-math,
   policy) fused with a rubric-based **LLM judge** under a documented fusion rule (guardrail
   fail overrides; a missing judge never becomes a silent pass).
4. **Regression-compares** the candidate against the baseline — the same suite that passes the
   good agent flags the sabotaged one.
5. On a regression, opens an **Action Center** task so a human **approves or blocks** the
   release, with an audit trail.

The wow: a naive test suite passes **both** agents. AgentProof catches v2.

## Business problem

Enterprises are moving AI agents from prototype to production faster than they can validate
them. A refund/claims agent that leaks PII or approves out-of-policy payouts is a direct
financial and compliance risk — and because agents are non-deterministic, "it demoed well"
is not "it's safe to ship." AgentProof is that bridge: repeatable, risk-tagged, adversarial
testing with a human-owned release gate, run on the **same control plane that governs
production** — you test your agents on UiPath's own governance fabric.

## UiPath components used

Listing only components **verified wired and running** in this build, plus the designed-but-
not-yet ones (marked ⬜) for honesty:

| Component | Role here | Status |
|---|---|---|
| **LLM Gateway / Trust Layer** | Governs every LLM-judge model call (no provider key in code) | ✅ live |
| **Coded Agent (Python SDK)** | The hybrid oracle, deployed as a serverless coded agent | ✅ published + invoked |
| **Action Center** | Human release gate (Approve/Block, audited) | ✅ real tasks created |
| **Orchestrator** | Runs the coded-agent job; jobs API for status/output | ✅ |
| Agent Builder | SUT v1/v2 + test-author (low-code) | ⬜ not yet |
| Test Cloud / Test Manager | N-run execution + result capture | ⬜ not yet |
| Maestro | Visual orchestration of the spine | ⬜ coded orchestration for now |

## Architecture

Full target pipeline (diagram + per-stage notes) is in
**[docs/architecture.md](docs/architecture.md)**.

```
SUT (v1 good / v2 sabotaged)
  -> hybrid oracle  [guardrails + LLM judge via LLM Gateway]   (coded agent on Automation Cloud)
  -> regression compare  (v1 baseline vs v2)
  -> Action Center human release gate  (approve / block)
```

## Setup & prerequisites

Local checks (Python 3.11+, no UiPath access needed — these use only the stdlib):
```bash
python3 guardrails/deterministic.py     # deterministic guardrail checks (PII / refund-math)
python3 tests/validate_scenarios.py     # validate the 12 tagged scenarios
python3 -m regression.compare           # regression-compare self-test + live result
```

Run on UiPath Automation Cloud (after installing deps + auth):
```bash
pip install uipath uipath-langchain
uipath auth                             # writes .env (org/tenant + token)
uipath pack && uipath publish -w        # deploy the oracle coded agent
uipath invoke main -f input.json        # run it on the cloud
python3 -m pipeline.orchestrate         # score -> regress -> open Action Center gate
```
Full prerequisites are in [PREREQUISITES.md](PREREQUISITES.md). Note: the UiPath Labs org used
here is on **staging** (`staging.uipath.com`), so `uipath auth` needs `--base-url` set to the
staging org/tenant.

## Coding-agent indication

**The entire code layer was built with a coding agent — Claude Code, via UiPath for
Coding Agents** — the coded oracle, deterministic guardrails, the LLM-judge + Gateway
wiring, the scenario set, regression-compare, the Action Center gate, and the pipeline
orchestrator. The **Maestro BPMN flow** was orchestrated on top by hand in the Maestro designer.
Per-artifact authorship (date · phase · what it built) is logged in
**[CODING_AGENTS.md](CODING_AGENTS.md)** and traceable in git history. Coding agents are
combined with UiPath-native components (LLM Gateway, Action Center, Orchestrator, Maestro). The
low-code **Agent Builder** SUT and an external-framework (LangChain) oracle wrapper are designed
but not yet built.

## License

Licensed under the **MIT License**. See [LICENSE](LICENSE).

on cloud :uipath invoke main -f /tmp/oracle_in.json
Who tests the tester?:python3 -m oracle.score_judge_vs_truth
The regression fires:python3 -m regression.compare
Human release gate:python3 -m pipeline.orchestrate

