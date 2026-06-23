# AgentProof — Prerequisites & Manual Downloads

Everything you install or sign up for **before** building. Python packages live in
[`requirements.txt`](requirements.txt); this file is the stuff you grab from a browser,
plus the accounts and one-time setup. Tick each box as you go.

---

## A. Install on each builder's machine (download / installer)

| Tool | Why you need it | Get it from | Verify |
|---|---|---|---|
| ☐ **Python 3.10+** (3.11 or 3.12 recommended) | Runtime for the coded agent + the `uipath` CLI | python.org/downloads | `python --version` |
| ☐ **Git** | Version control + the required public GitHub repo | git-scm.com | `git --version` |
| ☐ **VS Code** (or your IDE) | Where you and the coding agent write code | code.visualstudio.com | — |
| ☐ **Node.js LTS (18+)** | Required to install the Claude Code CLI (it ships via npm) | nodejs.org | `node --version` |
| ☐ **Claude Code CLI** | The coding agent → **bonus points** (UiPath for Coding Agents) | `npm install -g @anthropic-ai/claude-code` (check official install docs for the latest method) | `claude --version` |
| ☐ **uv** *(recommended, optional)* | Fast Python env/build tool UiPath's examples use; `pip` also works | astral.sh/uv | `uv --version` |

*Optional extra coding agents (any one is enough for the bonus, but variety reads well):* **Cursor** (standalone app, cursor.com), **OpenAI Codex CLI**, **Gemini CLI**.

---

## B. Create accounts & get credentials (browser only — nothing to install)

- ☐ **UiPath Automation Cloud account + Labs access** — submit the access form (≈3 business days). Note your **organization URL** and **tenant** name. *(Do this first — it's the long pole.)*
- ☐ **UiPath Personal Access Token (PAT)** — generate in Automation Cloud (Preferences → Personal Access Token). The `uipath auth` step uses it to publish from your machine.
- ☐ **LLM Gateway / Trust Layer enabled in the tenant** (BYO-LLM) — this is how the agent-under-test *and* the oracle call the model. No model API key lives in your code.
- ☐ **Devpost account** — register the team, pick **Track 3**.
- ☐ **GitHub account** — public repo, licensed MIT or Apache-2.0.
- ☐ **YouTube or Vimeo account** — to upload the ≤5-min demo video.
- ☐ *(Optional)* **Anthropic API key** — only if you want to test the oracle locally before the Gateway is available. **Not** used in the submitted solution.

---

## C. One-time setup commands (after the installs above)

Steps 1–3 are plain Python and are safe to run today.
**CLI verbs CONFIRMED** against the installed CLI (uipath 2.11.9, `uipath --help`, 2026-06-23):
`auth`, `init`, `run`, `pack`, `publish` all exist — plus `deploy` (pack+publish), `invoke`
(run a published agent), `list-models`, and `eval`. Still **`UNVERIFIED — confirm by
running`**: the exact files `uipath init` scaffolds and the Orchestrator/Maestro trigger
flow (verbs exist; the end-to-end deploy has not been executed yet).

```bash
# 1. Create + activate a virtual environment
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. (Only if you enabled Presidio for PII) download a spaCy model
# python -m spacy download en_core_web_sm     # lighter; or en_core_web_lg for accuracy

# 4. Authenticate the UiPath CLI to your cloud tenant (opens a browser) [verb CONFIRMED]
uipath auth

# 5. Scaffold → package → publish the coded agent to Automation Cloud  [verbs CONFIRMED]
uipath init                          # scaffold (exact files it creates: UNVERIFIED until run)
uipath run                           # execute the project
uipath pack                          # build the package
uipath publish                       # publish the package   (or: uipath deploy = pack+publish)
uipath list-models                   # list LLM Gateway models available to your tenant
```

After `uipath publish`, create a process from the package in Orchestrator and trigger it
from your Maestro flow — it runs **on the cloud**, not on your laptop.
*(Orchestrator/Maestro trigger flow `UNVERIFIED` until executed end-to-end on-platform.)*

---

## D. NOT required — don't waste time installing these

- ❌ **Docker** — not needed. UiPath packages your code into a `.nupkg` and runs it on cloud robots; you never containerize or self-host. *(You asked about Docker specifically — skip it for this stack.)*
- ❌ **A server / hosting / ngrok / cloud VM** — no. Nothing runs on your laptop in the final solution (see 7-day-plan.md §10).
- ❌ **A separate database** — use UiPath Data Fabric / storage buckets for baselines and state.

---

## Quick readiness check (you're ready to build when all pass)
- ☐ `python --version` → 3.10+
- ☐ `git --version` works
- ☐ `claude --version` works
- ☑ `uipath` CLI present — `uipath --help` works (CONFIRMED, uipath 2.11.9 via `pip install uipath`)
- ☐ `uipath auth` completes and writes a `.env` *(flow CONFIRMED; finish the browser login)*
- ☐ UiPath Labs access email received, org URL + tenant noted
- ☐ Devpost team registered on Track 3, GitHub repo created (MIT/Apache-2.0)
