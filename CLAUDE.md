# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

Personal AI writing tool built on Streamlit + Gemini API. No database, no authentication — single-user local app. UI strings are in Japanese.

## Commands

- Install dependencies: `pip3 install -r requirements.txt`
- Run the app: `streamlit run app.py`
- Smoke-test imports without hitting the API: `python3 -c "from app import PAGES; print(list(PAGES))"`

Runtime requires `GEMINI_API_KEY` in a `.env` at project root (copy `.env.example`). The key is obtained from Google AI Studio.

## Architecture

Single-page Streamlit app where the sidebar selects one of several independent feature modules. The whole app is driven by the `PAGES` dict in `app.py` — keys are sidebar labels, values are zero-arg `render` callables. Dict insertion order = sidebar order.

**Adding a feature is a 3-step pattern:**

1. Create `features/<name>.py` exporting `render()` (no args, no return).
2. In `app.py`, import the module and add an entry to `PAGES`.
3. Keep the feature self-contained: its own `SYSTEM_INSTRUCTION` constant, its own widgets, its own f-string prompt template, its own model and temperature choice.

**All Gemini calls go through `utils/gemini_client.py`:**
- `get_client()` lazily builds a singleton `genai.Client` from `GEMINI_API_KEY`.
- `generate(...)` is one-shot; `generate_stream(...)` yields text chunks. Streaming features pair the generator with `st.write_stream(...)`, which both renders incrementally and returns the full text — use that return value when you need to enable a download button.

**Per-feature conventions established by the three existing modules — mirror these in new features:**
- Model selector: `st.radio(["gemini-2.5-flash", "gemini-2.5-pro"], horizontal=True)`. Flash is the default for cost; Pro is opt-in for quality.
- Temperature is task-tuned, not user-facing: ~0.85 creative (blog), ~0.6 constrained (email reply), ~0.4 factual (summarize).
- `SYSTEM_INSTRUCTION` is a module-level multiline string. The per-call prompt is built inside `render()` as an f-string with `# Heading` sections — Gemini handles these as structured input cleanly.
- Validate required inputs at the top of the button handler and `return` early with `st.error(...)`. Do not raise.

## Planned features (Phase 2)

The following feature modules are planned but not yet implemented; add each under `features/` following the pattern above and wire into `PAGES`: 校正・推敲 (proofread), リライト / トーン変更 (rewrite), タイトル・見出し生成 (title generator), SNS投稿文生成 (sns post), 翻訳 (translator).
