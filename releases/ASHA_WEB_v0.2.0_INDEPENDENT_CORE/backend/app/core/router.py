from __future__ import annotations

from dataclasses import dataclass

from .resources import runtime_resources


@dataclass(frozen=True)
class RouteDecision:
    engine_id: str
    task_class: str
    reason: str
    requires_model: bool
    fallback: str
    resource_profile: str
    context_limit: int
    recommended_parallel_jobs: int


def classify_task(message: str, deep_think: bool = False) -> str:
    text = (message or "").strip()
    lowered = text.lower()
    if deep_think or len(text) > 1600 or any(k in lowered for k in ("تحلیل جامع", "مقایسه عمیق", "معماری", "طراحی سیستم", "برنامه‌ریزی")):
        return "reasoning"
    if any(k in lowered for k in ("کد", "برنامه نویسی", "باگ", "python", "javascript", "sql", "api")):
        return "coding"
    if any(k in lowered for k in ("خلاصه", "ترجمه", "بازنویسی", "متن", "نامه")):
        return "text"
    return "general"


def choose_route(message: str, deep_think: bool, engine_id: str | None, resources: dict | None = None) -> RouteDecision:
    resources = resources or runtime_resources()
    task_class = classify_task(message, deep_think)
    profile = resources.get("profile", "balanced")
    context_limit = int(resources.get("context_message_limit", 18))
    parallel_limit = int(resources.get("recommended_parallel_jobs", 2))
    if engine_id and engine_id != "offline-core":
        reason = "موتور پیکربندی‌شده انتخاب شد؛ داده، گفتگو و حافظه در کنترل هسته آشا باقی می‌مانند."
        return RouteDecision(engine_id, task_class, reason, True, "offline-core", profile, context_limit, parallel_limit)
    reason = "هیچ موتور زبانی پیکربندی نشده؛ فقط قابلیت‌های مستقل و قطعی هسته محلی قابل اجرا هستند."
    return RouteDecision("offline-core", task_class, reason, False, "none", profile, context_limit, parallel_limit)
