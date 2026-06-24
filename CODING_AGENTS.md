# Coding Agents — Authorship Log

Running record of every part of AgentProof built with a coding agent (Claude Code,
Codex, Cursor, Gemini CLI, etc.). This feeds the **coding-agent bonus** (shown in the
video + documented here). Add one row per meaningful contribution — do not backfill or
invent rows.

| Date | Phase | Coding agent used | What it built | Author |
|------|-------|-------------------|---------------|--------|
| 2026-06-23 | 1 (Day 2) | Claude Code | SUT v1/v2 spec docs (`sut/`) + deterministic guardrail interface & reference impls (`guardrails/deterministic.py`) | You (AI/strategy lead) |
| 2026-06-23 | 1 (Day 3) | Claude Code | 12 tagged test scenarios (`tests/scenarios.json`) + consistency validator + golden-set labeling rubric (`tests/`) | You (AI/strategy lead) |
| 2026-06-23 | 2 (Day 4) | Claude Code | LLM-judge oracle + documented hybrid fusion rule + agreement-rate machinery & self-test (`oracle/`) | You (AI/strategy lead) |
| 2026-06-23 | 4 (Day 6) | Claude Code | README completion (honest status), deck-start outline (`docs/deck-outline.md`) | You (AI/strategy lead) |
| 2026-06-23 | 4 (post-access) | Claude Code | Wired real LLM Gateway judge client from verified SDK source + live judge runner (`oracle/run_judge_live.py`) | You (AI/strategy lead) |
| 2026-06-23 | 4 (post-access) | Claude Code | Fence-tolerant verdict parser; LIVE-VERIFIED judge via Gateway (claude-sonnet-4-5), 2-scenario smoke test, 0 errors | You (AI/strategy lead) |
| 2026-06-23 | 4 (post-access) | Claude Code | raw_decode parser (trailing-text safe); full live judge run + judge-vs-ground-truth scorer (`oracle/score_judge_vs_truth.py`): 91.7%, 9/9 defects caught | You (AI/strategy lead) |
| 2026-06-24 | 3 (cloud deploy) | Claude Code | Packaged oracle as a coded agent (`main.py`, Pydantic IO, uv.lock) and **published + invoked it ON Automation Cloud** — job Successful, correct FAIL verdict via LLM Gateway | You (solo) |
| 2026-06-24 | 2 (regression) | Claude Code | Regression-compare (`regression/compare.py`) — baseline v1 vs candidate v2, pass-rate aware + self-test; fires on v2 (7 scenarios 100%→0%) | You (solo) |
| 2026-06-24 | 3 (HITL gate) | Claude Code | Action Center QuickForm release-gate (`action_gate/gate.py`) — creates real Approve/Block tasks on the cloud (task 100107643, retrievable, status pending) | You (solo) |
| 2026-06-24 | 5 (orchestration) | Claude Code | End-to-end pipeline (`pipeline/orchestrate.py`) chaining score → regression → Action Center gate in one run | You (solo) |
<!-- Add rows as work happens. No fabricated rows. -->
