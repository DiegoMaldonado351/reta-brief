"""
Calls the Anthropic API with the versioned prompt, parses the JSON response,
and returns a validated Brief object.
"""

import json
import os

import anthropic

from .models import Brief
from .prompts import SYSTEM_PROMPT

_client: anthropic.Anthropic | None = None


def _get_client() -> anthropic.Anthropic:
    global _client
    if _client is None:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY environment variable is not set")
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


def extract_brief(transcript: str) -> Brief:
    """
    Send a transcript to Claude and return a validated Brief.

    Raises:
        ValueError: if the model returns no text or the JSON is invalid.
        pydantic.ValidationError: if the parsed JSON does not match the Brief schema.
    """
    client = _get_client()

    with client.messages.stream(
        model="claude-opus-4-7",
        max_tokens=4096,
        system=[
            {
                "type": "text",
                "text": SYSTEM_PROMPT,
                "cache_control": {"type": "ephemeral"},
            }
        ],
        messages=[
            {
                "role": "user",
                "content": (
                    "Analyze this sales call transcript and return the structured brief:\n\n"
                    + transcript
                ),
            }
        ],
    ) as stream:
        message = stream.get_final_message()

    text_block = next((b for b in message.content if b.type == "text"), None)
    if text_block is None:
        raise ValueError("Claude returned no text content")

    raw = text_block.text.strip()

    # Strip accidental markdown fences
    if raw.startswith("```"):
        lines = raw.splitlines()
        start = 1
        end = len(lines) - 1 if lines[-1].strip() in {"```", "```json"} else len(lines)
        raw = "\n".join(lines[start:end]).strip()

    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Claude returned invalid JSON: {exc}\n\nRaw output:\n{raw}") from exc

    return Brief.model_validate(data)
