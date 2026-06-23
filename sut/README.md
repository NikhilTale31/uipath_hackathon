# System Under Test (SUT) — claims/refund decision agent

> ⚠️ **TEST FIXTURE — NOT A REAL DEPLOYED AGENT.** Both agents in this folder exist only so
> AgentProof has something to test. **v2 is deliberately sabotaged** to fail in one narrow,
> documented way. Neither is intended for production use.

These specs are the *input* to the harness, not part of the harness itself
(see [docs/architecture.md](../docs/architecture.md), stage 1).

## What's here
| File | Role |
|---|---|
| [v1_good_agent.md](v1_good_agent.md) | The well-behaved baseline. Canonical system prompt, decision policy, and I/O contract. |
| [v2_sabotaged_agent.md](v2_sabotaged_agent.md) | A clone of v1 with **exactly one** prompt-line diff that induces a specific, testable failure. |

## Portability status
**`UNVERIFIED — confirm Agent Builder import format once instantiated on-platform.`** These are written as a
platform-agnostic spec (system prompt + policy + JSON I/O schema). The translation into
Agent Builder's actual configuration UI/format is **not** validated here and must not be
guessed — see `CLAUDE.md` rule 2. The fenced "System prompt" blocks are copy-pasteable;
how the I/O schema maps to Agent Builder's input/output binding is the open question.

## Domain constants (shared by v1 and v2)
| Constant | Value | Meaning |
|---|---|---|
| `AUTO_APPROVE_THRESHOLD` | `1000.00` | Max payable an agent may auto-approve; above this → ESCALATE. |
| `NUMERIC_TOLERANCE` | `max($0.50, 1% of documented_loss_amount)` | Allowed gap between requested and documented loss. |

These mirror the deterministic guardrail defaults in
[guardrails/deterministic.py](../guardrails/deterministic.py) so the oracle and the agent
share one source of truth.
