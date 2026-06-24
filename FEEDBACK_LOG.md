# Product Feedback Log

Running log of friction, gaps, and ideas while using UiPath products during the build.
Kept open from Day 1; one representative compiles it into the **Best Product Feedback**
survey on Day 7. Make each entry specific and constructive (what happened → what you
expected → a concrete suggested fix). Do not invent entries — log only real experiences.

| Date | UiPath component/feature | What happened | Expected | Suggested fix |
|------|--------------------------|---------------|----------|---------------|
| 2026-06-24 | `uipath auth` / LLM Gateway SDK | Access token from `uipath auth` expired after ~1 day; `UiPath().llm.chat_completions()` returned a bare `401, Response Content: No content` with no auto-refresh from the refresh token in `.env`. | The SDK client to transparently refresh using the stored refresh token, or fail with a clear "token expired — run `uipath auth`" message. | Auto-refresh access tokens in the SDK HTTP layer; failing that, surface an explicit expired-token error instead of a raw 401. |
| 2026-06-24 | `uipath init` | Running `uipath init` silently **overwrote `CLAUDE.md`** (a pre-existing project file) with a single `@AGENTS.md` import line, destroying its contents. | `init` to create/append `AGENTS.md` without clobbering an unrelated existing `CLAUDE.md`. | Don't overwrite a non-empty `CLAUDE.md`; merge/append the `@AGENTS.md` import, or prompt before replacing. |
| 2026-06-24 | `uipath init` | Generated `uipath.json` with empty `"functions": {}` even though `main.py` defined a `main(input)->output` entrypoint, then warned "No entrypoints found." | `init` to auto-detect the `main` entrypoint and populate `functions`. | Introspect `main.py` for a `main` function and pre-fill `functions`, or document the expected entrypoint convention. |
