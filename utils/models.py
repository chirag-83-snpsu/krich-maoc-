"""Centralized Free-First Model Initialization File.

Automatically selects the best available LLM provider from `.env` or local
services so the entire LangGraph 101 suite runs smoothly with FREE models
out of the box.

Detection priority (override anytime with LLM_PROVIDER env var):
  1. Google Gemini Free Tier   (GEMINI_API_KEY or GOOGLE_API_KEY)
  2. Groq Free Tier            (GROQ_API_KEY)
  3. OpenRouter Free Tier      (OPENROUTER_API_KEY)
  4. Ollama Local (Free/Offline) (OLLAMA_ENABLED=true or reachable localhost:11434)
  5. OpenAI                    (OPENAI_API_KEY)
  6. Anthropic                 (ANTHROPIC_API_KEY)

If no API key is configured yet, imports still succeed cleanly and raising a
helpful RuntimeError happens only when an LLM call is actually attempted.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import requests
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_openai import ChatOpenAI

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(dotenv_path=_PROJECT_ROOT / ".env", override=False)


def _is_set(name: str) -> bool:
    val = os.getenv(name, "").strip()
    return bool(val) and not val.startswith("<") and val.lower() != "none"


def _ollama_reachable(base_url: str) -> bool:
    try:
        resp = requests.get(f"{base_url.rstrip('/')}/api/tags", timeout=0.6)
        return resp.ok
    except Exception:
        return False


def detect_provider(preferred_provider: str | None = None, preferred_model: str | None = None) -> dict[str, Any]:
    """Return metadata describing the active LLM provider and model.

    Honors optional per-workspace preference overrides when that provider has
    a configured credential, otherwise falls back through the free-first chain.
    """
    forced = (preferred_provider or os.getenv("LLM_PROVIDER", "")).strip().lower()
    if forced == "auto":
        forced = ""
    custom_model = (preferred_model or os.getenv("LLM_MODEL", "")).strip()

    gemini_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if (forced == "gemini" or (not forced and (_is_set("GEMINI_API_KEY") or _is_set("GOOGLE_API_KEY")))) and gemini_key:
        return {
            "provider": "gemini",
            "model": custom_model or "gemini-2.5-flash",
            "free_tier": True,
            "api_key_env": "GEMINI_API_KEY",
            "base_url": None,
        }

    if (forced == "groq" and _is_set("GROQ_API_KEY")) or (not forced and _is_set("GROQ_API_KEY")):
        return {
            "provider": "groq",
            "model": custom_model or "llama-3.3-70b-versatile",
            "free_tier": True,
            "api_key_env": "GROQ_API_KEY",
            "base_url": "https://api.groq.com/openai/v1",
        }

    if (forced == "openrouter" and _is_set("OPENROUTER_API_KEY")) or (not forced and _is_set("OPENROUTER_API_KEY")):
        return {
            "provider": "openrouter",
            "model": custom_model or "meta-llama/llama-3.3-70b-instruct:free",
            "free_tier": True,
            "api_key_env": "OPENROUTER_API_KEY",
            "base_url": "https://openrouter.ai/api/v1",
        }

    ollama_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").strip()
    if forced == "ollama" or os.getenv("OLLAMA_ENABLED", "").lower() == "true" or (
        not forced and _ollama_reachable(ollama_url)
    ):
        return {
            "provider": "ollama",
            "model": custom_model or os.getenv("OLLAMA_MODEL", "llama3.2"),
            "free_tier": True,
            "api_key_env": None,
            "base_url": f"{ollama_url.rstrip('/')}/v1",
        }

    if (forced == "openai" and _is_set("OPENAI_API_KEY")) or (not forced and _is_set("OPENAI_API_KEY")):
        return {
            "provider": "openai",
            "model": custom_model or "gpt-4.1-mini",
            "free_tier": False,
            "api_key_env": "OPENAI_API_KEY",
            "base_url": os.getenv("OPENAI_BASE_URL") or None,
        }

    if (forced == "anthropic" and _is_set("ANTHROPIC_API_KEY")) or (not forced and _is_set("ANTHROPIC_API_KEY")):
        return {
            "provider": "anthropic",
            "model": custom_model or "claude-haiku-4-5",
            "free_tier": False,
            "api_key_env": "ANTHROPIC_API_KEY",
            "base_url": None,
        }

    if forced and preferred_provider:
        return detect_provider(preferred_provider=None, preferred_model=None)

    return {
        "provider": "unconfigured",
        "model": custom_model or "gemini-2.5-flash",
        "free_tier": True,
        "api_key_env": "GEMINI_API_KEY / GROQ_API_KEY / OPENROUTER_API_KEY / Ollama",
        "base_url": None,
    }


def get_active_provider_info() -> dict[str, Any]:
    """Public helper for diagnostics, web UI, and CLI."""
    info = detect_provider()
    info["tavily_configured"] = _is_set("TAVILY_API_KEY")
    info["search_backend"] = "tavily" if info["tavily_configured"] else "duckduckgo+wikipedia (free)"
    return info


def build_model(
    temperature: float = 0.0,
    max_tokens: int | None = None,
    preferred_provider: str | None = None,
    preferred_model: str | None = None,
    timeout: float = 60.0,
):
    """Instantiate the configured chat model using free-first routing."""
    info = detect_provider(preferred_provider=preferred_provider, preferred_model=preferred_model)
    provider = info["provider"]
    model_name = info["model"]

    kwargs: dict[str, Any] = {"temperature": temperature, "timeout": timeout}
    if max_tokens is not None:
        kwargs["max_tokens"] = max_tokens

    if provider == "gemini":
        api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        return init_chat_model(f"google_genai:{model_name}", api_key=api_key, **kwargs)

    if provider == "groq":
        return ChatOpenAI(
            model=model_name,
            api_key=os.getenv("GROQ_API_KEY"),
            base_url=info["base_url"],
            **kwargs,
        )

    if provider == "openrouter":
        return ChatOpenAI(
            model=model_name,
            api_key=os.getenv("OPENROUTER_API_KEY"),
            base_url=info["base_url"],
            default_headers={
                "HTTP-Referer": "https://github.com/chirag-83-snpsu/krich-maoc-",
                "X-Title": "KRICHVORA AI Workforce Platform",
            },
            **kwargs,
        )

    if provider == "ollama":
        return ChatOpenAI(
            model=model_name,
            api_key="ollama",
            base_url=info["base_url"],
            **kwargs,
        )

    if provider == "openai":
        return init_chat_model(
            f"openai:{model_name}",
            api_key=os.getenv("OPENAI_API_KEY"),
            base_url=info["base_url"],
            **kwargs,
        )

    if provider == "anthropic":
        return init_chat_model(
            f"anthropic:{model_name}",
            api_key=os.getenv("ANTHROPIC_API_KEY"),
            **kwargs,
        )

    raise RuntimeError(
        "No LLM provider is configured yet. Set one FREE option in your .env file:\n"
        "  - GEMINI_API_KEY=<key>      (Google AI Studio free tier)\n"
        "  - GROQ_API_KEY=<key>        (Groq free tier, ultra fast)\n"
        "  - OPENROUTER_API_KEY=<key>  (OpenRouter :free models)\n"
        "  - Or run Ollama locally     (http://localhost:11434)\n"
        "Paid keys (OPENAI_API_KEY / ANTHROPIC_API_KEY) are also supported."
    )


class _LazyModelProxy:
    """Delays model instantiation until an attribute is used or invoked.

    Allows graph definitions, `langgraph dev`, and the web hub to import all
    agents cleanly even before the user pastes a free API key into `.env`.
    """

    def __init__(self) -> None:
        self._instance: Any = None

    def _get(self) -> Any:
        if self._instance is None:
            self._instance = build_model()
        return self._instance

    def reset(self) -> None:
        self._instance = None

    def __getattr__(self, name: str) -> Any:
        return getattr(self._get(), name)

    def invoke(self, *args: Any, **kwargs: Any) -> Any:
        return self._get().invoke(*args, **kwargs)

    async def ainvoke(self, *args: Any, **kwargs: Any) -> Any:
        return await self._get().ainvoke(*args, **kwargs)

    def bind_tools(self, *args: Any, **kwargs: Any) -> Any:
        return self._get().bind_tools(*args, **kwargs)

    def with_structured_output(self, *args: Any, **kwargs: Any) -> Any:
        return self._get().with_structured_output(*args, **kwargs)


model: Any = _LazyModelProxy()


def get_model(temperature: float = 0.0, max_tokens: int | None = None):
    """Compatibility helper matching agents/researcher and other modules."""
    if temperature == 0.0 and max_tokens is None:
        return model
    return build_model(temperature=temperature, max_tokens=max_tokens)


def get_raw_model(temperature: float = 0.0, max_tokens: int | None = None):
    """Return a concrete BaseChatModel instance (for libraries checking isinstance)."""
    if temperature == 0.0 and max_tokens is None:
        return model._get()
    return build_model(temperature=temperature, max_tokens=max_tokens)
