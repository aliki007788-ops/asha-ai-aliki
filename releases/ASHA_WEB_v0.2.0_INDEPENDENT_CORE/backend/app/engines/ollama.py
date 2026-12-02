from __future__ import annotations

import json
from urllib.parse import urlparse
from typing import AsyncIterator

import httpx


class OllamaEngine:
    """Local-first adapter for a user-operated Ollama server; no cloud key required."""

    engine_id = "ollama-local"

    def __init__(self, base_url: str, model: str, timeout: float = 240.0):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def public_status(self) -> dict:
        return {"id": self.engine_id, "label": self.model or "مدل محلی Ollama", "provider_type": "local-runtime", "local": (urlparse(self.base_url).hostname or "").lower() in {"localhost", "127.0.0.1", "::1"}, "configured": bool(self.base_url and self.model), "available": bool(self.base_url and self.model), "connection_state": "not_probed", "model": self.model or None}

    async def stream(self, messages: list[dict[str, str]], *, deep_think: bool = False) -> AsyncIterator[str]:
        if not self.base_url or not self.model:
            raise RuntimeError("برای استفاده از Ollama، آدرس و نام مدل محلی را در تنظیمات سرور وارد کنید")
        payload = {"model": self.model, "messages": messages, "stream": True, "options": {"temperature": 0.25 if deep_think else 0.65}}
        timeout = httpx.Timeout(self.timeout, connect=5.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            async with client.stream("POST", f"{self.base_url}/api/chat", json=payload) as upstream:
                if upstream.status_code >= 400:
                    body = (await upstream.aread()).decode("utf-8", "replace")[:1200]
                    raise RuntimeError(f"موتور محلی Ollama پاسخ HTTP {upstream.status_code} داد: {body}")
                async for line in upstream.aiter_lines():
                    if not line:
                        continue
                    try:
                        item = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if item.get("error"):
                        raise RuntimeError(str(item["error"]))
                    content = item.get("message", {}).get("content")
                    if isinstance(content, str) and content:
                        yield content
                    if item.get("done"):
                        break
