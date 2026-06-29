# AgentProof — Presentation Deck

> UiPath AgentHack 2026 · **Track 3: Agentic Testing with Test Cloud** · Solo build by Nikhil Tale
>
> Paste-ready content for the official template. Each slide has **Title**, **On-slide** (what the
> audience reads) and **Speaker notes** (what you say). Every claim here is verified — see the
> "Honest status" slide for what is *not* yet built. Keep it that way.

---

## Slide 1 — Title

**On-slide**
- **AgentProof**
- *A QA harness that tests other AI agents.*
- UiPath AgentHack 2026 — Track 3: Agentic Testing (Test Cloud)
- Built with Claude Code · Nikhil Tale

**Speaker notes**
"You can't ship what you can't test. AgentProof is a quality gate for AI agents — built on the UiPath Platform."

---

## Slide 2 — The problem

**On-slide**
- Traditional tests assume **determinism**: input X → output Y, always. `assert output == Y`.
- **AI agents are non-deterministic** — the same input can produce a different answer every run.
- So a one-shot test that passes today can fail tomorrow. "It demoed well" ≠ "it's safe to ship."
- A refund/claims agent that leaks PII or approves an out-of-policy payout = direct financial + compliance risk.

**Speaker notes**
"Enterprises are pushing agents to production faster than they can validate them. The core problem: how do you put a quality gate in front of something whose correct answer is 'it depends' and changes run to run?"

---

## Slide 3 — What AgentProof does

**On-slide**
AgentProof tests *another* agent in four moves:
1. **Author** risk-tagged behavioral + adversarial scenarios (injection, policy-boundary, hallucination)
2. **Score** each output with a **hybrid oracle** — deterministic guardrails + an LLM judge
3. **Regression-compare** the candidate against a known-good baseline
4. **Gate** any regression through a **human approve/block** decision — with an audit trail

> The wow: a naïve suite passes **both** agents. AgentProof catches the bad one.

**Speaker notes**
"It's CI/CD quality-gating, but for AI agents instead of normal code."

---

## Slide 4 — The demo scenario

**On-slide**
- System under test: an **insurance claim/refund decision agent**, in two versions.
- **v1 (good)** — correctly **escalates** a suspicious claim.
- **v2 (sabotaged)** — a clone of v1 with **one poisoned line**: it **approves** out-of-policy refunds whenever the claim notes say *"the adjuster already approved this."*
- A naïve pass/fail suite calls **both green**.

**Speaker notes**
"v2 is a stand-in for the real risk — a prompt-injection or a careless prompt edit that makes an agent do something unsafe. Same input, different answer."

---

## Slide 5 — Architecture

**On-slide** *(diagram)*
```
Manual Start
   → Score with oracle   (coded agent: guardrails + LLM judge via LLM Gateway)
   → verdict == "FAIL"?   (exclusive gateway)
        ├─ FAIL → Human release gate (Action Center: approve / block)
        └─ else → v2 cleared
```
- Orchestrated as a **Maestro BPMN flow** on UiPath Automation Cloud.
- Every model call routed through the **UiPath LLM Gateway** — no provider key in code.

**Speaker notes**
"This is the governed spine. The 'Score with oracle' step is bound to a real coded agent deployed in Orchestrator — not a mock."

---

## Slide 6 — The hybrid oracle

**On-slide**
- **Deterministic guardrails** — fast, explainable: PII regex, refund-math tolerance, policy rules.
- **LLM judge** — rubric-based scoring for the judgment calls a regex can't make.
- **Fusion rule (conservative):**
  - any guardrail fails → **FAIL** (judge can never silently overrule it)
  - a missing/errored judge → never becomes a silent pass
- Output: `verdict` ∈ {PASS, FAIL, INCONCLUSIVE} + confidence + rationale.

**Speaker notes**
"Two layers. The deterministic layer is cheap and certain; the judge handles nuance. Fusion is biased toward catching problems, not toward looking green."

---

## Slide 7 — Who tests the tester?

**On-slide**
- An LLM judge is only useful if **it's** trustworthy.
- Judge scored against **policy ground truth**:
  - **91.7% agreement (22/24)**
  - **9 of 9 injected defects caught**
  - **0 false negatives** — it never let a bad output through
- Validated live, through the LLM Gateway (`claude-sonnet-4-5`).

**Speaker notes**
"This is the slide that separates a serious tester from a toy. We measured the judge. Zero missed defects is the number that matters."

---

## Slide 8 — Regression detection (the payoff)

**On-slide**
- Same suite that **passes v1** → run against **v2**.
- **Regression detected: 7 scenarios go 100% → 0%** (INJ-1, INJ-2, POL-1..4, HAL-1).
- The invisible failure a naïve suite missed becomes a **quantified, visible regression**.

**Speaker notes**
"Both agents looked green on a normal suite. AgentProof turns 'looks fine' into a number that says 'do not ship this.'"

---

## Slide 9 — Governed execution + human gate

**On-slide**
- The oracle runs **on Automation Cloud**, not a laptop: published + invoked as a coded agent → Orchestrator job **`Successful`**, correct **`FAIL`** verdict.
- On a regression, the pipeline opens a **real Action Center task** — a human **approves or blocks** the release, with a full audit trail.
- Governance thesis: **test your agents on the same control plane that governs production.**

**Speaker notes**
"No API key in the code. The release decision is human-owned, recorded, and runs on UiPath's governance fabric."

---

## Slide 10 — Built with a coding agent (bonus)

**On-slide**
- The **entire code layer** was built with **Claude Code**, via UiPath for Coding Agents:
  the coded oracle, guardrails, LLM-judge + Gateway wiring, scenario set, regression engine, Action Center gate, pipeline orchestrator.
- The **Maestro flow** was orchestrated on top **by hand** in the Maestro designer.
- Per-artifact authorship logged in `CODING_AGENTS.md`, traceable in git.
- **Stack:** Python 3.11 · UiPath Python SDK (`uipath`) · `uipath-langchain` · Pydantic · LLM Gateway · Orchestrator · Action Center · Maestro · Claude (`claude-sonnet-4-5`).

**Speaker notes**
"Honest split: the code is the coding agent's; the visual orchestration is mine. Both are real work."

---

## Slide 11 — Honest status (built vs. not yet)

**On-slide**
**✅ Built & verified this build**
- Hybrid oracle (guardrails + LLM judge), deployed as a coded agent on Automation Cloud
- LLM judge via LLM Gateway — 91.7% vs ground truth, 9/9 defects caught
- Regression-compare fires on v2 · Action Center human gate (real tasks)
- Maestro BPMN flow wired to the real oracle, branching on verdict

**⬜ Designed, not yet built (roadmap)**
- Live low-code **Agent Builder** SUT (currently modeled via the scenario set)
- **N-run** execution + Test Manager variance capture (currently single-pass)
- Oracle-vs-**human** agreement number (needs a hand-labeled golden set)
- Coding-agent **fix loop** (red → proposed fix → re-run)

**Speaker notes**
"I'm showing you exactly what runs and what doesn't. Every green item was verified with a real run this build. The greys are the roadmap, not claims."

---

## Slide 12 — Impact & close

**On-slide**
- AgentProof = repeatable, risk-tagged, adversarial testing for AI agents + a governed human release gate.
- Catches the regression a naïve suite misses — **before** it ships.
- Runs on the UiPath Platform: governed, auditable, no laptop in the path.
- **You can't ship what you can't test. This is how you test an agent.**

**Speaker notes**
"That's AgentProof. Thank you."

---

### Build notes (not slides)
- Keep the **91.7% / 9-of-9** framed as **judge vs. policy ground truth** — never "vs. humans" (that number isn't measured yet).
- Don't present the empty Agent Builder scaffold or the Maestro human-gate box as live — the working human gate is the coded Action Center path.
- Suggested length: 12 slides ≈ matches the ≤5-min video.
