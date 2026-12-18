"""
Vultr Serverless Inference client (OpenAI-compatible).

Primary key: VULTR_INFERENCE_API_KEY
Model: AEROSYNC_LLM_MODEL or VULTR_INFERENCE_MODEL
Default model: deepseek-v4.1-flash-1214

Note (2026-12-18): George asked for "DeepSeek 1217"; the live Vultr catalog
only listed deepseek-v4.1-flash-1214 and deepseek-v4.1-flash-1214:free for
DeepSeek. We default to deepseek-v4.1-flash-1214 (paid id preferred over :free).
"""

from __future__ import annotations

import os
from typing import Any, Optional

DEFAULT_BASE_URL = "https://api.vultrinference.com/v1"
#: Closest catalog id to the requested "DeepSeek 1217" (1217 not in catalog).
DEFAULT_MODEL = "deepseek-v4.1-flash-1214"

_CLIENT = None


def get_inference_api_key() -> Optional[str]:
    """Return Vultr inference key. Gemini/Google keys are legacy-only and ignored."""
    key = (os.getenv("VULTR_INFERENCE_API_KEY") or "").strip()
    return key or None


def get_llm_model() -> str:
    """Configurable model id; prefers AEROSYNC_LLM_MODEL then VULTR_INFERENCE_MODEL."""
    for name in ("AEROSYNC_LLM_MODEL", "VULTR_INFERENCE_MODEL"):
        value = (os.getenv(name) or "").strip()
        if value:
            return value
    return DEFAULT_MODEL


def get_base_url() -> str:
    base = (os.getenv("VULTR_INFERENCE_BASE_URL") or "").strip()
    return base.rstrip("/") if base else DEFAULT_BASE_URL


def reset_client() -> None:
    """Drop cached client (tests / key rotation)."""
    global _CLIENT
    _CLIENT = None


def get_openai_client():
    """OpenAI SDK client pointed at Vultr Serverless Inference."""
    global _CLIENT
    if _CLIENT is not None:
        return _CLIENT

    api_key = get_inference_api_key()
    if not api_key:
        raise RuntimeError(
            "VULTR_INFERENCE_API_KEY is not set. "
            "Gemini/GOOGLE_API_KEY are legacy optional and are not used."
        )

    try:
        from openai import OpenAI
    except ImportError as exc:
        raise RuntimeError(
            "The 'openai' package is required for Vultr inference. "
            "Install with: pip install openai"
        ) from exc

    _CLIENT = OpenAI(base_url=get_base_url(), api_key=api_key)
    return _CLIENT


def chat_completion(
    messages: list[dict[str, Any]],
    *,
    tools: Optional[list[dict[str, Any]]] = None,
    tool_choice: Optional[str] = None,
    model: Optional[str] = None,
    temperature: float = 0.2,
) -> Any:
    """Single chat.completions.create against Vultr (OpenAI-compatible)."""
    client = get_openai_client()
    kwargs: dict[str, Any] = {
        "model": model or get_llm_model(),
        "messages": messages,
        "temperature": temperature,
    }
    if tools:
        kwargs["tools"] = tools
        if tool_choice is not None:
            kwargs["tool_choice"] = tool_choice
    return client.chat.completions.create(**kwargs)
