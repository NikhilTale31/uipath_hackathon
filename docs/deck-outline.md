# Presentation deck — starting outline (Day 6)

> **Status: ~10% (skeleton only), NOT ~80%.** This is the "deck start" deliverable — a slide
> structure for Teammate D to build in the official template. Several slides have no real
> artifact to show yet (see the gap flags); those are the same blockers as the video shot
> list. Do not fill a slide with a screenshot that doesn't exist.

| # | Slide | Content | Real artifact today? |
|---|-------|---------|----------------------|
| 1 | Title | AgentProof · Track 3 · team · one-line hook | ✅ text only |
| 2 | Problem | "You can't ship what you can't test" — non-deterministic agents, refund/PII risk | ✅ (README business problem) |
| 3 | The trap | Good vs sabotaged agent; a naive suite passes both | ⚠️ concept real; live demo of agents ❌ |
| 4 | What AgentProof does | The 5-step pipeline (author → run N× → hybrid oracle → regression → HITL → fix) | ✅ diagram (docs/architecture.md) |
| 5 | Architecture on UiPath | Maestro spine, Test Cloud, Gateway, Action Center | ❌ not wired — design only |
| 6 | The hybrid oracle | Guardrails + LLM judge, documented fusion rule | ⚠️ logic real (local); real judge ❌ |
| 7 | "Who tests the tester?" | Golden-set agreement number | ❌ NOT YET RUN — no number exists |
| 8 | Governance moat | Test agents on the same control plane that governs production | ❌ not demonstrated |
| 9 | Built with coding agents | Claude Code authorship (CODING_AGENTS.md), the fix loop | ⚠️ build story ✅; fix loop ❌ |
| 10 | Impact / ask | From prototype to production-ready; vote | ✅ text only |

**Bottom line for the deck:** slides 1–2, 4, and the build-story half of 9 can be made real
today. Slides 5, 7, 8 and the demo halves of 3, 6, 9 depend on platform work that does not
exist in this repo — they are blockers, not slide-writing tasks.
