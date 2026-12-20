from __future__ import annotations

import json
import os
import urllib.request
from typing import Type, TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


def _config() -> tuple[str, str, str, str]:
    provider = os.getenv("LLM_PROVIDER", "ollama").lower()
    model = os.getenv("LLM_MODEL", "gemma4:e2b")
    if provider == "openrouter":
        return provider, model, "https://openrouter.ai/api/v1/chat/completions", os.getenv("OPENROUTER_API_KEY", "")
    return provider, model, os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1") + "/chat/completions", ""


def available() -> tuple[bool, str]:
    provider, _, _, key = _config()
    if provider == "openrouter" and not key:
        return False, "OPENROUTER_API_KEY is not set"
    return True, provider


def complete_json(system: str, user: str, schema: Type[T], temperature: float = 0.1) -> T:
    provider, model, url, key = _config()
    payload = {
        "model": model,
        "temperature": temperature,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "response_format": {"type": "json_object"},
    }
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = f"Bearer {key}"
        headers["HTTP-Referer"] = "https://localhost"
    request = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            body = json.loads(response.read().decode())
    except Exception as exc:
        raise RuntimeError(f"LLM request failed ({provider}/{model}): {exc}") from exc
    content = body["choices"][0]["message"]["content"]
    if isinstance(content, list):
        content = "".join(part.get("text", "") for part in content)
    try:
        return schema.model_validate_json(content)
    except Exception as exc:
        raise RuntimeError(f"LLM returned invalid {schema.__name__} JSON: {exc}\n{content[:1000]}") from exc
