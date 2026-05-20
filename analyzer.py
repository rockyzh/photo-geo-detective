"""Vision API wrapper. Supports OpenAI (GPT-4o) and Anthropic (Claude).

CSP concept — Abstraction: callers just hand us bytes and get structured JSON.
The neural network behind the API is hidden.
"""
from __future__ import annotations

import base64
import json
import re
from dataclasses import dataclass
from typing import Any

from prompts import SYSTEM_PROMPT, USER_PROMPT


@dataclass
class AnalyzerConfig:
    provider: str            # "openai" | "anthropic"
    api_key: str
    model: str | None = None # optional override


def _strip_json(text: str) -> str:
    """Models sometimes wrap JSON in ```json fences. Strip them defensively."""
    text = text.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.DOTALL)
    if fence:
        return fence.group(1)
    # Try to extract the first {...} block if there is leading prose.
    brace = text.find("{")
    if brace > 0:
        text = text[brace:]
    return text


def analyze(image_bytes: bytes, mime_type: str, cfg: AnalyzerConfig) -> dict[str, Any]:
    if cfg.provider == "openai":
        return _analyze_openai(image_bytes, mime_type, cfg)
    if cfg.provider == "anthropic":
        return _analyze_anthropic(image_bytes, mime_type, cfg)
    raise ValueError(f"Unknown provider: {cfg.provider}")


def _analyze_openai(image_bytes: bytes, mime_type: str, cfg: AnalyzerConfig) -> dict[str, Any]:
    from openai import OpenAI

    client = OpenAI(api_key=cfg.api_key)
    b64 = base64.b64encode(image_bytes).decode("ascii")
    data_url = f"data:{mime_type};base64,{b64}"

    resp = client.chat.completions.create(
        model=cfg.model or "gpt-4o",
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": USER_PROMPT},
                    {"type": "image_url", "image_url": {"url": data_url}},
                ],
            },
        ],
        temperature=0.2,
    )
    raw = resp.choices[0].message.content or "{}"
    return json.loads(_strip_json(raw))


def _analyze_anthropic(image_bytes: bytes, mime_type: str, cfg: AnalyzerConfig) -> dict[str, Any]:
    import anthropic

    client = anthropic.Anthropic(api_key=cfg.api_key)
    b64 = base64.b64encode(image_bytes).decode("ascii")

    resp = client.messages.create(
        model=cfg.model or "claude-sonnet-4-5",
        max_tokens=2000,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {"type": "base64", "media_type": mime_type, "data": b64},
                    },
                    {"type": "text", "text": USER_PROMPT},
                ],
            }
        ],
        temperature=0.2,
    )
    raw = "".join(block.text for block in resp.content if getattr(block, "type", "") == "text")
    return json.loads(_strip_json(raw))
