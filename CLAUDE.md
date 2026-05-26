# RETA-BRIEF

A backend that takes a financial advisor sales call transcript and uses Claude to extract a structured pre-call intelligence brief.

## Purpose

Automates the "reading between the lines" work advisors do before a follow-up call — surface key financials, readiness score, concerns, gaps, and suggested questions from raw conversation text.

## Project structure

```
reta/
  prompts.py    — versioned system prompt (PROMPT_VERSION + SYSTEM_PROMPT)
  models.py     — Pydantic v2 schemas (Brief, FinancialProfileItem, enums)
  extractor.py  — Anthropic API call + JSON parse + validation
  storage.py    — optional Supabase persistence (no-ops gracefully if unconfigured)
main.py         — FastAPI: POST /briefs/generate
run_demo.py     — CLI runner with a built-in sample transcript
```

## Architecture

```
transcript (str)
    │
    ▼
extractor.extract_brief()
    │  client.messages.stream() — claude-opus-4-7, 4096 max_tokens
    │  system prompt has cache_control: ephemeral (prompt caching)
    │
    ▼
raw JSON string
    │  strip markdown fences if present
    │  json.loads()
    │
    ▼
Brief.model_validate(data)   ← Pydantic v2 enforces schema
    │
    ▼
Brief (typed Pydantic model)
    │
    ├─► FastAPI returns GenerateResponse (brief + brief_id + prompt_version)
    └─► run_demo.py prints formatted output to terminal
```

## Key design decisions

**Prompt separated from execution.** `prompts.py` holds the system prompt and a `PROMPT_VERSION` string. Updating the prompt means changing one file; the version lets you correlate stored briefs to the prompt that produced them.

**Schema enforced twice.** The system prompt embeds the JSON schema as plain text so Claude knows exactly what to produce. `models.py` then validates the output with Pydantic — if Claude drifts, you get an explicit `ValidationError` rather than a silent bad brief.

**`str, Enum` pattern.** `Confidence` and `RiskProfile` inherit from both `str` and `Enum`. This makes them serialize as plain strings in JSON/Pydantic while still being enum-checked in Python.

**Prompt caching.** The static system prompt is sent with `cache_control: {"type": "ephemeral"}`. On repeated calls Claude can serve the prompt from cache, cutting latency and input-token cost.

**Streaming with `get_final_message()`.** Uses `client.messages.stream()` + `stream.get_final_message()` to avoid HTTP timeouts on long transcripts without needing to handle individual stream events.

**Optional Supabase layer.** `storage.save_brief()` returns `None` silently if `SUPABASE_URL`/`SUPABASE_SERVICE_KEY` are absent or `supabase` package is not installed. The rest of the app never checks the return value for correctness, so storage is a true opt-in.

## Running

```powershell
pip install -r requirements.txt
$env:ANTHROPIC_API_KEY = "sk-ant-..."

# CLI demo
python run_demo.py

# API server
uvicorn main:app --reload
# POST http://localhost:8000/briefs/generate  {"transcript": "..."}
```

## Extending

- **New prompt version:** bump `PROMPT_VERSION` in `prompts.py`, update `SYSTEM_PROMPT`, add new fields to `Brief` in `models.py`.
- **Enable storage:** copy `.env.example` to `.env`, fill in Supabase vars, uncomment `supabase` in `requirements.txt`, run the `CREATE TABLE` DDL from `storage.py`.
- **Different model:** change the `model=` string in `extractor.py`. The prompt is model-agnostic.
