from __future__ import annotations

import json
from typing import AsyncIterator

import httpx


class OpenAICompatibleEngine:
    engine_id = "openai-compatible"

    def __init__(self, base_url: str, model: str, api_key: str = "", timeout: float = 180.0):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.api_key = api_key
        self.timeout = timeout

    def public_status(self) -> dict:
        return {"id": self.engine_id, "label": self.model or "موتور سازگار", "provider_type": "compatible", "local": self._is_local(), "configured": bool(self.base_url and self.model), "available": bool(self.base_url and self.model), "connection_state": "not_probed", "model": self.model or None}

    def _is_local(self) -> bool:
        return "127.0.0.1" in self.base_url or "localhost" in self.base_url or "[::1]" in self.base_url

    async def stream(self, messages: list[dict[str, str]], *, deep_think: bool = False) -> AsyncIterator[str]:
        if not self.base_url or not self.model:
            raise RuntimeError("موتور سازگار کامل پیکربندی نشده است")
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {"model": self.model, "messages": messages, "stream": True, "temperature": 0.25 if deep_think else 0.65}
        timeout = httpx.Timeout(self.timeout, connect=15.0)
        async with httpx.AsyncClient(timeout=timeout) as client:
            async with client.stream("POST", f"{self.base_url}/chat/completions", headers=headers, json=payload) as upstream:
                if upstream.status_code >= 400:
                    body = (await upstream.aread()).decode("utf-8", "replace")[:1200]
                    raise RuntimeError(f"موتور مدل پاسخ HTTP {upstream.status_code} داد: {body}")
                async for line in upstream.aiter_lines():
                    if not line or not line.startswith("data:"):
                        continue
                    raw = line[5:].strip()
                    if raw == "[DONE]":
                        break
                    try:
                        item = json.loads(raw)
                    except json.JSONDecodeError:
                        continue
                    if item.get("error"):
                        raise RuntimeError(str(item["error"]))
                    delta = item.get("choices", [{}])[0].get("delta", {}).get("content")
                    if isinstance(delta, str) and delta:
                        yield delta
