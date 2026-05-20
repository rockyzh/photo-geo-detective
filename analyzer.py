"""Vision API wrapper. Supports Azure OpenAI (GPT-4o), OpenAI, and Anthropic.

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
    provider: str            # "azure" | "openai" | "anthropic"
    api_key: str
    model: str | None = None # deployment name (azure) or model id (openai/anthropic)
    # Azure-only
    azure_endpoint: str | None = None    # e.g. https://my-aoai.openai.azure.com
    azure_api_version: str = "2024-10-21"


def _strip_json(text: str) -> str:
    """Models sometimes wrap JSON in ```json fences. Strip them defensively."""
    text = text.strip()
    fence = re.match(r"^```(?:json)?\s*(.*?)\s*```$", text, re.DOTALL)
    if fence:
        return fence.group(1)
    brace = text.find("{")
    if brace > 0:
        text = text[brace:]
    return text


def analyze(image_bytes: bytes, mime_type: str, cfg: AnalyzerConfig) -> dict[str, Any]:
    if cfg.provider in ("azure", "openai"):
        return _analyze_openai_like(image_bytes, mime_type, cfg)
    if cfg.provider == "anthropic":
        return _analyze_anthropic(image_bytes, mime_type, cfg)
    raise ValueError(f"Unknown provider: {cfg.provider}")


def _openai_client(cfg: AnalyzerConfig):
    if cfg.provider == "azure":
        from openai import AzureOpenAI

        if not cfg.azure_endpoint:
            raise ValueError("Azure provider requires azure_endpoint")
        return AzureOpenAI(
            api_key=cfg.api_key,
            api_version=cfg.azure_api_version,
            azure_endpoint=cfg.azure_endpoint,
        )
    from openai import OpenAI

    return OpenAI(api_key=cfg.api_key)


def _analyze_openai_like(image_bytes: bytes, mime_type: str, cfg: AnalyzerConfig) -> dict[str, Any]:
    client = _openai_client(cfg)
    b64 = base64.b64encode(image_bytes).decode("ascii")
    data_url = f"data:{mime_type};base64,{b64}"

    # For Azure, "model" is the *deployment name* you created in AI Foundry.
    model = cfg.model or ("gpt-4o" if cfg.provider == "openai" else "gpt-4o")

    resp = client.chat.completions.create(
        model=model,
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
