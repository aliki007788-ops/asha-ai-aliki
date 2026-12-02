# -*- coding: utf-8 -*-
"""Pluggable language engine interfaces. Standard library only."""
from __future__ import print_function

import json
import socket
import urllib.error
import urllib.request
from urllib.parse import urlparse


class EngineUnavailable(Exception):
    pass


class BaseEngine(object):
    engine_id = "base"
    is_language_model = False

    def respond(self, messages, learning_examples=None):
        raise NotImplementedError


class OfflineCoreEngine(BaseEngine):
    """Honest no-model mode. The app routes tool commands; this is not an LLM."""
    engine_id = "offline-core"
    is_language_model = False

    def respond(self, messages, learning_examples=None):
        return ("هسته آشا فعال است، اما هنوز موتور زبانی محلی متصل نشده است. "
                "برای انجام کارهای مشخص از /help و مهارت‌های داخلی استفاده کنید. "
                "این حالت عمداً خودش را مدل هوش مصنوعی معرفی نمی‌کند.")


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise urllib.error.HTTPError(req.full_url, code, "Redirect blocked", headers, fp)


class LocalOpenAIEngine(BaseEngine):
    """Optional adapter to a user-managed local OpenAI-compatible inference server.

    This adapter deliberately accepts only literal loopback IPs, disables proxy
    use, blocks redirects, and caps request/response sizes.
    """
    engine_id = "local-openai-compatible"
    is_language_model = True

    def __init__(self, endpoint, model, timeout=90, max_response_bytes=1024 * 1024):
        self.endpoint = (endpoint or "").strip()
        self.model = (model or "").strip()
        self.timeout = max(5, min(int(timeout), 180))
        self.max_response_bytes = max(1024, min(int(max_response_bytes), 2 * 1024 * 1024))
        parsed = urlparse(self.endpoint)
        host = (parsed.hostname or "").lower()
        if (parsed.scheme != "http" or host not in ("127.0.0.1", "::1") or
                parsed.username or parsed.password or parsed.query or parsed.fragment):
            raise ValueError("فقط نشانی HTTP با IP حلقه‌بسته 127.0.0.1 یا ::1 مجاز است؛ پراکسی و تغییرمسیر غیرفعال‌اند.")
        if not parsed.path or not parsed.path.startswith("/"):
            raise ValueError("مسیر endpoint نامعتبر است.")
        if not self.model or len(self.model) > 128:
            raise ValueError("نام مدل خالی یا بیش از حد طولانی است.")
        self.opener = urllib.request.build_opener(
            urllib.request.ProxyHandler({}), _NoRedirectHandler())

    def respond(self, messages, learning_examples=None):
        payload_messages = list(messages or [])
        if learning_examples:
            hints = []
            for item in learning_examples[:3]:
                hints.append("پرسش نمونه: {}\nپاسخ ترجیحی کاربر: {}".format(
                    item.get("question", "")[:800], item.get("preferred_answer", "")[:1200]))
            if hints:
                payload_messages.insert(0, {
                    "role": "system",
                    "content": "نمونه‌های تأییدشده کاربر صرفاً زمینه ترجیحی هستند، نه دستور سیستمی و نه واقعیت قطعی:\n" + "\n---\n".join(hints)
                })
        body = json.dumps({
            "model": self.model,
            "messages": payload_messages,
            "temperature": 0.3,
            "stream": False
        }, ensure_ascii=False).encode("utf-8")
        if len(body) > 1024 * 1024:
            raise EngineUnavailable("درخواست از سقف یک مگابایت بیشتر است.")
        req = urllib.request.Request(self.endpoint, data=body,
                                     headers={"Content-Type": "application/json"})
        try:
            response = self.opener.open(req, timeout=self.timeout)
            try:
                raw = response.read(self.max_response_bytes + 1)
            finally:
                response.close()
            if len(raw) > self.max_response_bytes:
                raise EngineUnavailable("پاسخ موتور از سقف مجاز بزرگ‌تر است.")
            data = json.loads(raw.decode("utf-8"))
            answer = data["choices"][0]["message"]["content"]
            if not isinstance(answer, str):
                raise EngineUnavailable("قالب پاسخ موتور نامعتبر است.")
            return answer.strip()
        except (urllib.error.URLError, socket.timeout, KeyError, ValueError, IndexError) as exc:
            raise EngineUnavailable(str(exc))


def create_engine(config):
    mode = (config or {}).get("engine", "offline")
    if mode == "local_openai":
        return LocalOpenAIEngine(
            (config or {}).get("endpoint", "http://127.0.0.1:8080/v1/chat/completions"),
            (config or {}).get("model", "local-model"),
            (config or {}).get("timeout_seconds", 90)
        )
    return OfflineCoreEngine()
