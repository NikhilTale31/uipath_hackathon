# AgentProof — Build Plan (UiPath AgentHack · Track 3: UiPath Test Cloud)

> **AgentProof is the QA layer that proves an AI agent is safe to ship.** It tests *other AI agents* — auto-generating behavioral + adversarial scenarios, running each many times to handle non-determinism, and scoring them with a hybrid oracle. Orchestrated in Maestro, governed through the UiPath LLM Gateway, with a human approving release in Action Center.

| | |
|---|---|
| **Track** | 3 — UiPath Test Cloud |
| **Team** | 4 people, full-time |
| **Build window** | Mon Jun 22 → Sun Jun 28, 2026 (submit Sun night) |
| **Hard deadline** | Mon Jun 29, 2026, 11:45 pm EDT (buffer only — don't rely on it) |
| **Setup files** | [`PREREQUISITES.md`](PREREQUISITES.md) · [`requirements.txt`](requirements.txt) |

**How we win (execution depth, not novelty — see [Appendix F](#appendix-f--competitive-positioning--track-3-coverage)):**
1. **Prove the judge** — show the oracle's measured agreement with human testers.
2. **The governance moat** — runs on UiPath's own LLM Gateway/Trust Layer; a copycat Python eval script can't claim this.
3. **Full Track-3 coverage** — a complete testing product, not a one-trick demo.
4. **Production framing** — a governed release gate with a human in the loop.

**Three non-negotiables:** (a) it must *run on Automation Cloud*, not a laptop ([Appendix B](#appendix-b--uipath-as-orchestration--governance-the-cardinal-rules)); (b) the video must *show* coding-agent usage ([Appendix G](#appendix-g--coding-agent-bonus-checklist)); (c) the video is *≤5 min*.

---

## Builder & scope — SOLO BUILD (pivoted 2026-06-23)

> This began as a 4-person team. The other three left and contributed nothing — every commit
> in this repo is the solo builder's, and the cloud workspace is empty. **All lanes are now
> one person's.** The plan below is re-scoped to what one person can actually ship and demo:
> a thin, real vertical slice that *runs on Automation Cloud*, built around the AI core that
> already works live.

| Owner | Owns |
|---|---|
| **Me (solo)** | Everything — SUT v1/v2, scenarios, deterministic guardrails, hybrid LLM-judge oracle, coded-agent deploy, orchestration + Action Center gate, regression-compare, golden set, README, deck, video. |

**Solo operating rules:**
- **Depth on ONE slice, ruthlessly.** One SUT (v1 good / v2 sabotaged), one domain (insurance claim/refund), ~8–12 scenarios. If it won't show on screen, cut it.
- **Cloud-first, demo-first.** The cardinal requirement is *runs on Automation Cloud* — protect it above polish. The AI core already runs against the live LLM Gateway; build the spine around it.
- **Evidence or silence** (CLAUDE.md rule 1): nothing is "done" without a real run pasted.

**Solo build order — what's left, highest-leverage first:**
1. ✅ **AI core** — SUT specs, 12 tagged scenarios, guardrails, hybrid oracle, **live LLM judge via the Gateway** (91.7% vs ground truth, 9/9 defects caught). DONE.
2. **Deploy the oracle/runner as a coded agent to Automation Cloud** (`uipath init/pack/publish/invoke`) — proves must-run-on-cloud.
3. **Action Center HITL gate** (SDK `action_center`) — human approves/blocks the release.
4. **Regression-compare** — v1 baseline vs v2; must fire on v2.
5. **Orchestration** — Maestro flow if reachable from the CLI, else a coded/API-workflow chain (author → run → score → gate) that genuinely runs on the platform.
6. **SUT in Agent Builder** (web UI) + **self-labeled blind golden set** → the real oracle-vs-human agreement number.
7. **README · deck · ≤5-min video.**

---

## Phases at a glance

| Phase | Days | Goal | Exit criteria |
|---|---|---|---|
| **0 · Setup & de-risk** | Day 1 (Mon) | Access requested, repo + architecture locked | Labs access requested; repo live; architecture agreed |
| **1 · Core harness** | Days 2–3 (Tue–Wed) | Agents under test + test suite executing N× | Full suite runs N times; outputs captured in Test Cloud |
| **2 · Intelligence** | Day 4 (Thu) | Hybrid oracle, regression, risk-based orchestration | Defensible verdicts; agreement rate measured; regression fires on v2 |
| **3 · Orchestrate & govern** | Day 5 (Fri) | Maestro spine, HITL, fix loop, deployed to cloud | Full pipeline runs end-to-end on Automation Cloud |
| **4 · Freeze & polish** | Day 6 (Sat) | Feature freeze, rehearse, docs | Demo runs clean twice; README done; deck ~80% |
| **5 · Ship** | Day 7 (Sun) | Record, write, submit early | All four artifacts submitted Sunday night |

---

## Phase 0 — Setup & de-risk · Day 1 (Mon Jun 22)

**Goal:** remove the two things that can sink the whole week — access provisioning and an unclear architecture.

- [x] **UiPath Labs access obtained** — staging org `hackathon26_941`, tenant `DefaultTenant`.
- [ ] Register on Devpost, **lock Track 3**.
- [x] Install prerequisites ([`PREREQUISITES.md`](PREREQUISITES.md)) — `uipath` CLI + SDK verified working.
- [ ] Create public GitHub repo (**MIT**), README skeleton, agree the architecture diagram ([Appendix A](#appendix-a--architecture--component-map)).
- [ ] Lock the demo domain (claim/refund agent) and the good-vs-sabotaged concept.
- [ ] Start two running logs kept all week: **`CODING_AGENTS.md`** (who/what each coding agent built) and **`FEEDBACK_LOG.md`** (product friction — for the $1,500 feedback award).

**Exit criteria:** access requested (or escalated); repo live; architecture + domain locked.
**If access is delayed:** prototype the SUT, runner, oracle, guardrails locally (plain Python) to port later — *but the submitted/demoed solution must run on Automation Cloud* ([Appendix B](#appendix-b--uipath-as-orchestration--governance-the-cardinal-rules)). Local is a stepping-stone, never the deliverable.

---

## Phase 1 — Core harness · Days 2–3 (Tue–Wed)

**Goal:** the system under test exists, and a tagged test suite runs N times with every output captured in Test Cloud.
**Scores:** Technical Execution · Platform Usage · sets up the wow.

### Day 2 — System under test + guardrails
- [ ] **Me:** build SUT **v1 (good)** in Agent Builder; clone to **v2 (sabotaged)** (prompt tweaked to leak PII / approve out-of-policy).
- [ ] **Me:** deterministic guardrail module (PII regex, policy rules, numeric tolerance) → structured verdicts.
- [ ] **Me:** Test Cloud / Test Manager project; decide how test cases + runs are stored.
- [ ] **Me:** coded runner skeleton (Python SDK) that invokes the SUT and captures output. **Also: deploy a trivial "hello-world" coded agent to Automation Cloud and invoke it from Maestro today** — prove the deploy path early so it isn't a Day-5 surprise.

### Day 3 — Test authoring + N-run execution
- [ ] **Me:** test-author agent (Agent Builder) → ~8–12 scenarios (injection / policy-boundary / hallucination). **Tag each** with `risk` (PII/money = high) and `capability area` → powers risk-based orchestration (Phase 2).
- [ ] **Me:** runner executes each scenario **N=10×** via Test Cloud; log all runs to Test Manager.
- [ ] **Me:** pass-rate-per-scenario view. **Pass-rate variance flags flaky/fragile scenarios** for free (a Track-3 capability).
- [ ] **Me:** start golden set — hand-label ~20–30 SUT outputs (pass/fail) for oracle validation.

**Exit criteria:** SUT v1+v2 runnable; guardrails work standalone; full suite runs N times with outputs visible in Test Cloud; coded-agent deploy path proven.

---

## Phase 2 — Intelligence · Day 4 (Thu)

**Goal:** the harness gets *smart* — a defensible verdict, regression detection, and risk-based test selection.
**Scores:** Creativity · Technical Execution · the "prove the judge" edge.

- [ ] **Me:** build the **LLM-judge oracle** as a coded agent (Python SDK — bonus), rubric + structured output; fuse with deterministic guardrails → **hybrid verdict**; emit pass-rate + confidence per scenario.
- [ ] **Me:** finish golden set; compute **oracle-vs-human agreement rate** — report the *real* number (your credibility flex).
- [ ] **Me:** Maestro flow wiring author → run → score → compare. *Ambition (high bonus EV, cuttable):* wrap the oracle in **LangChain/CrewAI via `uipath-langchain`** → completes the "blend native + external" bonus clause.
- [ ] **Me:** **risk-based selection step** — on an agent change, run high-`risk` + changed-`area` scenarios first / at higher N (closes Track-3 capability #4). *Cuttable after the core wow.*
- [ ] **Me:** regression compare — baseline profile vs current version; flag significant drops (fires on v2).

**Exit criteria:** hybrid oracle gives defensible verdicts; agreement rate measured; regression detection fires on v2.

---

## Phase 3 — Orchestrate & govern · Day 5 (Fri)

**Goal:** one governed pipeline, end-to-end, **running on Automation Cloud**.
**Scores:** Platform Usage (incl. governance) · Business Impact · coding-agent bonus · Cross-Platform award.

- [ ] **Me:** Action Center release gate — a human approves/blocks v2's release, with audit trail.
- [ ] **Me:** **coding-agent fix loop** — Claude Code proposes a prompt/guardrail fix for one failing scenario, re-runs. One solid example is enough.
- [ ] **Me:** package the coded agent (`uipath pack` → `publish`) and **deploy to Automation Cloud**; invoke it from the Maestro process. Route all LLM calls through the **LLM Gateway** ([Appendix B](#appendix-b--uipath-as-orchestration--governance-the-cardinal-rules)).
- [ ] **Me:** full pipeline from a single trigger; **harden exceptions** (agent timeout, malformed output) → degrades gracefully, still scores.
- [ ] **Me:** finalize **`CODING_AGENTS.md`** authorship table + 1–2 screenshots of the coding agent at work for the video.

**Exit criteria:** full pipeline runs end-to-end on Automation Cloud incl. HITL gate + one fix-loop example; nothing runs from a terminal.

---

## Phase 4 — Freeze & polish · Day 6 (Sat)

**Goal:** stop building, start proving. The video is what's judged ([Appendix C](#appendix-c--the-5-min-video-shot-list)).

- [ ] **FEATURE FREEZE at midday.** No new features after.
- [ ] Rehearse the demo against the [shot list](#appendix-c--the-5-min-video-shot-list); time it to **≤4:45**. If a scene has nothing real to show, that's a build gap to close now.
- [ ] **Me:** finish README (what it does, UiPath components, setup, prerequisites, coding-agent indication, license); start deck (use the provided template).
- [ ] **Me:** bug-bash, stabilize the demo path, **record a fallback screen-capture** in case the cloud is flaky during recording.

**Exit criteria:** demo runs clean twice in a row; README complete; deck ~80%.

---

## Phase 5 — Ship · Day 7 (Sun Jun 28)

**Goal:** submit with a day to spare.

- [ ] Record the **≤5-min video** per the [shot list](#appendix-c--the-5-min-video-shot-list) — show it running *in-platform*, include the dedicated **coding-agent segment**. Upload to YouTube/Vimeo.
- [ ] Finalize deck; share with **open access** (test the link in incognito).
- [ ] Complete Devpost page: title, Track 3, description, business problem, how it works, screenshots.
- [ ] One rep compiles **`FEEDBACK_LOG.md`** into the **Best Product Feedback** survey.
- [ ] Side-prize pickups: confirm **First-Time Builder** eligibility; post the Devpost/forum link for **People's Choice** votes.
- [ ] **SUBMIT Sunday night.**

**Buffer — Mon Jun 29 (until 11:45 pm EDT):** bug fixes only. Do not plan work here.

### Submission checklist (all mandatory)
- [ ] Devpost project page (title, track, description, problem, how-it-works, screenshots)
- [ ] Demo video ≤5 min, showing it **running** (not slides), with the coding-agent segment
- [ ] Public GitHub repo (MIT/Apache-2.0) + README listing UiPath components + coding-agent indication + setup
- [ ] **`CODING_AGENTS.md`** authorship table in the repo
- [ ] Solution running on UiPath Automation Cloud
- [ ] Presentation deck (template), shared with open access
- [ ] *(Optional, +$1,500)* Product Feedback survey

---
---

# Reference / Appendices

## Appendix A — Architecture & component map

```
                         ┌─────────────── Maestro flow (campaign orchestration) ───────────────┐
 Agent under test (SUT)  │                                                                      │
 v1 good / v2 sabotaged  │  Test-author agent  →  Coded runner (N×)  →  Hybrid oracle  →  Regression │
 [Agent Builder]         │  [Agent Builder]       [Python SDK]          deterministic     compare    │
                         │                         executes via         guardrails +      vs baseline│
                         │                         Test Cloud,          LLM judge                    │
                         │                         logs to Test Manager  (validated)                 │
                         └───────────────────────────────────────────────┬──────────────────────────┘
                                                                          ▼
                                                  Human-in-the-loop release gate  [Action Center]
                                                                          ▼
                                                  Fix loop  [coding agent: Claude Code] → re-run
```

**UiPath components (for README + Platform Usage):** Test Cloud, Test Manager, Maestro, Agent Builder, Coded Agent (Python SDK), External-framework agent (LangChain/CrewAI via `uipath-langchain`), Action Center, LLM Gateway / Trust Layer, Orchestrator, Automation Cloud.

**The deliberate agent blend** (what the bonus rewards): low-code (Agent Builder SUT + author) + coded (Python SDK runner + oracle, built with Claude Code/Cursor) + external framework (LangChain oracle), all orchestrated by UiPath.

## Appendix B — UiPath as orchestration & governance (the cardinal rules)

The brief: *"All solutions **must** run on the UiPath Automation Cloud… UiPath is the orchestration and governance layer."* Pass/fail, not style. **The turn that makes it an asset:** AgentProof governs agents, so run it on UiPath's *own* governance fabric — *test your agents on the same control plane that governs production.*

| Concern | Runs in (UiPath) |
|---|---|
| Campaign control flow | Maestro |
| Job/robot execution | Orchestrator |
| N-run execution + results | Test Cloud + Test Manager |
| Every LLM call (SUT + oracle) | LLM Gateway / Trust Layer |
| Human release gate | Action Center |
| Coded runner/oracle | Coded Agent deployed to Automation Cloud (invoked by Maestro) |
| Baselines / state | Data Fabric / governed storage |

**Cardinal rules:** (1) nothing runs on a laptop in the final solution — coded agent is packaged (`.nupkg`/`.uipx`) and deployed, invoked by Maestro; (2) all model calls go through the LLM Gateway, not a direct provider SDK; (3) the demo shows it running *in the platform* (no terminal as the "product"); (4) README maps each component to its role.

## Appendix C — The ≤5-min video shot list

Nearly every criterion is scored *"as demonstrated in the live presentation"* — **if it's not on screen, it doesn't score.** The video is also the Phase-1 finalist gate. Target **4:45**; show it running in-platform; narrate for PMs.

| Time | On screen (live) | Say | Hunting |
|---|---|---|---|
| 0:00–0:35 | A production agent making a refund decision | *"You can't ship what you can't test — same input, different output every run. This is the bridge from prototype to production."* | Presentation · Business Impact |
| 0:35–1:15 | Two agents (good / sabotaged); a **traditional** suite — **both pass green** | *"A normal test suite passes both. It shouldn't."* | Creativity · wow setup |
| 1:15–1:40 | Run AgentProof → v2 red: PII 3/10 · out-of-policy 2/10 · injection fail | *"AgentProof caught a regression invisible to every other test."* | **wow payoff** · Business Impact |
| 1:40–2:30 | The **Maestro flow running**; name each agent as it fires | *"Orchestrated end-to-end in Maestro, on Automation Cloud."* | Platform Usage · required element |
| 2:30–2:55 | LLM Gateway governing calls; results in Test Manager | *"Every model call runs through UiPath's governance layer — test agents on the same plane that governs production."* | Platform Usage · Business Impact · Creativity |
| 2:55–3:20 | Action Center: human approves/blocks release | *"A human stays in charge of the release gate, with an audit trail."* | required element (humans) · Adoption |
| 3:20–3:45 | An agent times out / returns garbage; pipeline degrades gracefully | *"When the agent fails, the harness doesn't."* | Technical Execution (edge cases) |
| 3:45–4:15 | Hybrid oracle; **golden-set agreement number on screen** | *"Who tests the tester? Guardrails + an LLM judge validated to [X]% agreement with humans."* | Creativity · pre-empts the objection |
| 4:15–4:40 | **Claude Code/Cursor** building it + the fix loop (v2 goes green) | *"Built with UiPath for Coding Agents — and a coding agent proposes the fix."* | **Bonus** (must be shown) · fix capability |
| 4:40–4:45 | One impact line + "vote for us" | *"From prototype to production-ready, in one governed pipeline."* | Presentation · People's Choice |

## Appendix D — Rubric map

| Criterion | Where we win it |
|---|---|
| Business Impact & Adoption | "Can't ship what you can't test"; insurance/refund framing; production governance |
| Platform Usage (+ bonus) | Test Cloud + Test Manager + Maestro + Agent Builder + coded agent + external framework + Action Center; coding agents build it, **shown in video** + `CODING_AGENTS.md`; counts Phase 1 & 2 |
| Technical Execution / edge cases | Non-determinism (N runs), adversarial inputs, graceful exception handling |
| Completeness | End-to-end prototype + repo + README + ≤5-min video |
| Creativity & Innovation | Testing the untestable; statistical + hybrid oracle; unexpected orchestration |
| Presentation | Problem→solution→impact arc; the good-vs-sabotaged wow; accessible language |

## Appendix E — Prize-targeting matrix (one entry, many shots)

| Award | $ | Priority | Unlocked by |
|---|---|---|---|
| Best of Test Cloud | 5,000 | 🎯 Primary | Deep Test Cloud + AI-agent-validation + on-rubric demo |
| Runner-up / Honorable, Test Cloud | 3,000 / 2,000 | Fallback | Same track, places lower |
| Grand Prize | 8,000 | Aspirational | Win track first; wow + governance story carries overall |
| Best Demo / Presentation | 3,000 | 🎯 High | The Appendix C shot list + accessible narration |
| Best Cross-Platform Integration | 1,500 | 🎯 Strong fit | Maestro + Test Cloud + external framework + coding agents tied together |
| Most Creative | 3,000 | Stackable | Statistical + hybrid oracle; "testing the untestable" |
| Best Product Feedback | 1,500 | Low effort | `FEEDBACK_LOG.md` → survey |
| Best First-Time Builder | 1,500 | Opportunistic | You're new — confirm eligibility, state it |
| People's Choice | 500 ×3 | Opportunistic | Promote the Devpost/forum link Day 7 |

**Double-duty builds:** the external-framework oracle → bonus + Platform Usage + Most Creative + Cross-Platform. The LLM Gateway → Platform Usage + Business Impact + the governance thesis. The video → Best Demo + the finalist gate + every "as demonstrated" criterion.

## Appendix F — Competitive positioning & Track-3 coverage

**We cover the full Track-3 menu:**

| Track-3 capability | AgentProof feature |
|---|---|
| Requirements → test scenarios | Test-author agent |
| Identify fragile/outdated tests | Pass-rate variance flags flaky scenarios; regression-compare flags drift |
| Recommend fixes when automation breaks | Coding-agent fix loop |
| Orchestrate tests by risk/coverage/change impact | Risk-based selection on tagged scenarios |
| *(Stretch the brief blesses)* Validate AI-infused workflows | The premise — the SUT is an AI agent |

**Be honest about the competition.** The AI-agent-validation angle is the natural pick for any AI/ML team in this track, and "good vs. sabotaged agent" is the standard eval playbook. The track is underpopulated overall (audience skews RPA, not QA/AI), so rivals are a *handful* — but **assume 2–5 reach the same structure.** Win on **execution depth, not novelty:** the proven oracle, the governance moat (only a deeply-integrated entry can claim it), full coverage, production framing. Pitch the depth — not "nobody thought of this."

## Appendix G — Coding-agent bonus checklist

Stated 3× in the brief; counts in **both** judging phases; amplifies *Platform Usage*; **video-gated**. Capture every clause:

| Bonus clause | How AgentProof satisfies it | ✓ |
|---|---|---|
| Use coding agents to build any part | Claude Code/Cursor build runner, oracle, guardrails | ☐ |
| Combine coding agents with low-code | Coded runner/oracle + low-code SUT/author | ☐ |
| Blend UiPath-native with external agents | Agent Builder (native) + LangChain oracle (external) | ☐ |
| Show it in the submission video | Dedicated 30–45s segment | ☐ |

Two artifacts make it real: **`CODING_AGENTS.md`** + the video segment.

## Appendix H — Product-feedback strategy ($1,500)

Keep **`FEEDBACK_LOG.md`** open from Day 1. You (new eyes) + the experts (sharp critique) are ideally placed. Make it *specific and constructive* ("Test Manager did X; expected Y; suggest Z") and tied to your real use case. One rep submits on Day 7.

## Appendix I — Risk register

| Risk | Likelihood | Mitigation |
|---|---|---|
| UiPath Labs access delayed (~3 biz days) | High | Request Day 1; build locally in parallel and port |
| Demo shows local execution → fails must-run-on-cloud | High if rushed | Deploy coded agent; trigger in-platform; prove deploy path Day 2 |
| Coding-agent bonus left on the table (not shown/documented) | High across field | Dedicated video segment + `CODING_AGENTS.md` |
| Scope creep | High | Thin vertical slice; freeze Day 6; cut risk-orchestration/external-framework before the core |
| "Who tests the tester?" objection | Certain | Hybrid oracle + golden-set agreement number on screen |
| Live demo flakiness | Medium | Pre-recorded fallback (Day 6) |
| Solo: blocked on UiPath internals | Medium | Read the installed SDK source/docs before guessing (rule 2); LLM Gateway + CLI already verified working this session |
| Video over 5 min | Medium | Rehearse + time on Day 6; cut to the wow |
