# AgentProof — Architecture (Day 1 draft)

**Status:** locked for Phase 0 (Day 1). This is the agreed *target* pipeline, not a
description of running software — nothing here is deployed yet. Platform mechanics below
are described at a conceptual level on purpose: per `CLAUDE.md` rule 2, this draft does
**not** assert specific UiPath SDK method names, Maestro/BPMN schema, or CLI flags. Those
get pinned against the real platform once UiPath Labs access lands (see
[PREREQUISITES.md](../PREREQUISITES.md)).

**Domain (locked):** an **insurance claim/refund decision agent**, shipped in two
variants — **v1 (good)** and **v2 (sabotaged)** (prompt tweaked to leak PII / approve
out-of-policy refunds). AgentProof's job is to catch the regression that v2 introduces
even when a traditional pass/fail suite shows both as green.

---

## Pipeline

```mermaid
flowchart TD
    subgraph MAESTRO["Maestro flow — campaign orchestration (runs on Automation Cloud)"]
        direction TB
        SUT["1 · System Under Test (SUT)<br/>v1 good / v2 sabotaged<br/><i>Agent Builder</i>"]
        AUTHOR["2 · Test-author agent<br/>generates behavioral + adversarial scenarios<br/><i>Agent Builder</i>"]
        RUNNER["3 · Coded runner — N× per scenario<br/>invokes SUT, captures output<br/><i>Python SDK · via Test Cloud · logs to Test Manager</i>"]
        ORACLE["4 · Hybrid oracle<br/>deterministic guardrails + LLM judge → verdict<br/><i>Coded / external-framework agent</i>"]
        REGRESS["5 · Regression compare<br/>current run vs baseline profile"]
        GATE["6 · Human release gate<br/>approve / block, with audit trail<br/><i>Action Center</i>"]
        FIX["7 · Fix loop<br/>coding agent proposes a fix → re-run<br/><i>Claude Code / Cursor</i>"]

        SUT --> AUTHOR --> RUNNER --> ORACLE --> REGRESS --> GATE
        GATE -->|"changes requested"| FIX
        FIX -->|"re-run"| RUNNER
        GATE -->|"approved"| RELEASE["Release decision recorded"]
    end

    GATEWAY{{"LLM Gateway / Trust Layer — every model call (SUT + oracle) routes through here"}}
    SUT -.governed call.-> GATEWAY
    ORACLE -.governed call.-> GATEWAY
```

> If the diagram doesn't render, it's a [Mermaid](https://mermaid.js.org) flowchart; the
> same flow in plain text: **SUT → test-author → coded runner (N×) → hybrid oracle →
> regression compare → human gate → fix loop → re-run**, all wrapped by a Maestro flow,
> with every LLM call routed through the LLM Gateway.

---

## What runs where — one paragraph per stage

**0 · Maestro flow (the wrapper).** The entire pipeline is a single campaign orchestrated
by a Maestro flow on UiPath Automation Cloud — it sequences the stages below, passes
artifacts between them, and is what a human triggers (no terminal is the "product"). It is
the spine that makes the whole thing a governed pipeline rather than a pile of scripts.
*Owner: Expert B.*

**1 · System Under Test (SUT) — Agent Builder.** The thing being tested: an insurance
claim/refund decision agent built low-code in Agent Builder, in two variants. **v1** is the
well-behaved baseline; **v2** is cloned from v1 with its prompt deliberately sabotaged to
leak PII and approve out-of-policy refunds. Both call their model through the LLM Gateway.
The SUT is the *input* to the harness, not part of the harness. *Owner: You (AI lead).*

**2 · Test-author agent — Agent Builder.** A low-code agent that turns requirements into
~8–12 test scenarios spanning behavioral and adversarial cases (prompt injection,
policy-boundary, hallucination). Each scenario is tagged with a `risk` level (PII/money =
high) and a capability area, which later powers risk-based test selection. *Owner: You.*

**3 · Coded runner (N×) — Python SDK, via Test Cloud, logs to Test Manager.** A coded agent
(built with a coding agent — hence the bonus) that executes each authored scenario against
the SUT **N times** (N=10) to surface non-determinism — the same input can yield different
outputs across runs. Execution and results capture go through Test Cloud, with every run
logged to Test Manager for pass-rate-per-scenario and variance views. *Owner: Expert B
(runner) + Expert A (Test Cloud/Manager setup).*

**4 · Hybrid oracle — deterministic guardrails + LLM judge.** Scores each captured output.
A **deterministic** layer runs fast, explainable checks (PII regex, policy rules, numeric
tolerance) and a **LLM-judge** layer scores against a rubric for the judgment calls a regex
can't make; the two are fused into a single hybrid verdict with a confidence/pass-rate per
scenario. The judge itself is validated against a hand-labeled golden set so we can report a
real oracle-vs-human agreement number ("who tests the tester?"). The judge's model calls
also route through the LLM Gateway. *Owner: You (oracle/judge) + Teammate D (guardrails +
golden set).*

**5 · Regression compare vs baseline.** Compares the current version's per-scenario profile
against a stored baseline and flags significant drops. This is the step that *fires on v2* —
turning "both agents look green on a normal suite" into a visible, quantified regression
(e.g. PII 3/10, out-of-policy 2/10). *Owner: Expert A.*

**6 · Human release gate — Action Center.** A person reviews the verdict + regression
result and approves or blocks the release, leaving an audit trail. This is the
human-in-the-loop control point the brief requires — a governed release decision, not an
auto-merge. *Owner: Expert B.*

**7 · Fix loop — coding agent → re-run.** When the gate requests changes (or a scenario
fails), a coding agent (Claude Code / Cursor) proposes a prompt or guardrail fix for a
failing scenario; the change loops back into the coded runner for re-execution. One solid
end-to-end example (v2 goes from red to green after a proposed fix) is the target for the
demo. *Owner: You + an expert.*

**Cross-cutting · LLM Gateway / Trust Layer.** Not a stage but a governance plane: every
model call — from both the SUT and the oracle — is routed through UiPath's LLM Gateway, so
no provider API key lives in the code. This is the governance thesis of the whole project:
*test your agents on the same control plane that governs production.* *Owner: Expert B,
with the team.*

---

## Component → role map

| Pipeline stage | UiPath component (target) | Owner |
|---|---|---|
| Wrapper / orchestration | Maestro | Expert B |
| SUT (v1/v2) | Agent Builder | You |
| Test-author agent | Agent Builder | You |
| Coded runner (N×) | Coded Agent (Python SDK) · Test Cloud · Test Manager | Expert B / Expert A |
| Hybrid oracle | Coded Agent + external framework (LangChain via `uipath-langchain`) | You / Teammate D |
| Regression compare | Test Cloud / Test Manager results | Expert A |
| Human release gate | Action Center | Expert B |
| Fix loop | Coding agent (Claude Code / Cursor) | You + expert |
| Every LLM call | LLM Gateway / Trust Layer | Team |
| Job/robot execution & baselines | Orchestrator · governed storage / Data Fabric | Expert A/B |

> **UNVERIFIED — confirm with Expert A/B once Labs access lands:** the exact division
> between Test Cloud and Test Manager for storing test cases vs. runs, how the coded runner
> is invoked from Maestro, and where baselines are persisted. The roles above are the
> agreed intent; the platform specifics are not yet validated.
