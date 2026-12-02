from __future__ import annotations

import os
from urllib.parse import urlparse
from typing import Any

from .ollama import OllamaEngine
from .openai_compatible import OpenAICompatibleEngine


def _get(name: str, default: str = "") -> str:
    return os.getenv(name, default).strip()


def _url_policy(url: str, allow_remote: bool) -> bool:
    """Accept only explicit HTTP(S) endpoints; remote hosts require server opt-in."""
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        if parsed.scheme not in {"http", "https"} or not host:
            return False
        if parsed.username or parsed.password or parsed.query or parsed.fragment:
            return False
        local = host in {"localhost", "127.0.0.1", "::1"}
        return local or allow_remote
    except ValueError:
        return False


def configured_engines() -> list[Any]:
    """Build engines from server-side config. Secrets never enter API responses."""
    timeout = float(_get("ASHA_ENGINE_TIMEOUT", "180"))
    kind = _get("ASHA_ENGINE", "offline").lower()
    fallback_model = _get("ASHA_MODEL")
    engines: list[Any] = []

    ollama_url = _get("ASHA_OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    ollama_model = _get("ASHA_OLLAMA_MODEL", fallback_model)
    openai_url = _get("ASHA_BASE_URL")
    openai_model = _get("ASHA_COMPAT_MODEL", fallback_model)
    openai_key = _get("ASHA_API_KEY")
    allow_remote = _get("ASHA_ALLOW_REMOTE", "0").lower() in {"1", "true", "yes"}

    if kind in {"ollama", "auto"} and ollama_model and _url_policy(ollama_url, allow_remote):
        engines.append(OllamaEngine(ollama_url, ollama_model, timeout=max(timeout, 30)))
    if kind in {"openai-compatible", "openai_compatible", "auto"} and openai_url and openai_model and _url_policy(openai_url, allow_remote):
        engines.append(OpenAICompatibleEngine(openai_url, openai_model, openai_key, timeout))
    return engines


def resolve_engine(preferred_id: str | None = None):
    if preferred_id == "offline-core":
        return None
    engines = configured_engines()
    if preferred_id:
        return next((engine for engine in engines if engine.engine_id == preferred_id), None)
    return engines[0] if engines else None


def public_engine_catalog() -> dict[str, Any]:
    engines = configured_engines()
    rows = [engine.public_status() for engine in engines]
    rows.insert(0, {"id": "offline-core", "label": "هسته مستقل آشا", "provider_type": "builtin", "local": True, "configured": True, "available": True, "model": None})
    active = engines[0].engine_id if engines else "offline-core"
    return {"active": active, "items": rows, "policy": "local-first"}
