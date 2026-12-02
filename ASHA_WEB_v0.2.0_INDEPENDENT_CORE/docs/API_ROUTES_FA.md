# مسیرهای API — ASHA Web 0.2.0

تمام مسیرها same-origin هستند. مسیرهای نوشتنی Origin مرورگر را بررسی می‌کنند. نشست با کوکی امضاشده `asha_visitor` مشخص می‌شود.

| Method | Path | شرح |
|---|---|---|
| GET | `/api/v1/health` | سلامت برنامه و وضعیت پیکربندی موتور |
| GET | `/api/v1/capabilities` | وضعیت واقعی قابلیت‌ها |
| GET | `/api/v1/engines` | کاتالوگ موتورهای پیکربندی‌شده، بدون اسرار |
| GET | `/api/v1/models` | سازگاری برای فهرست انتخاب موتور |
| GET | `/api/v1/system/resources` | پروفایل منابع CPU/RAM و بودجه زمینه |
| POST | `/chat/stream` | چت SSE، بازیابی دانش و ذخیره پیام |
| GET/POST | `/api/v1/conversations` | فهرست و ایجاد گفتگو |
| GET | `/api/v1/conversations/{id}/messages` | بازیابی پیام‌های گفتگو |
| PATCH | `/api/v1/conversations/{id}` | تغییر عنوان |
| DELETE | `/api/v1/conversations/{id}` | بایگانی گفتگو |
| GET/POST | `/api/v1/memories` | فهرست و افزودن حافظه |
| DELETE | `/api/v1/memories/{id}` | حذف حافظه |
| GET | `/api/v1/skills` | فهرست مهارت‌های مجاز |
| POST | `/api/v1/skills/{skill_id}/run` | اجرای یک مهارت داخلی |
| POST | `/api/v1/skills/calculator` | مسیر سازگاری ماشین‌حساب |
| GET/POST | `/api/v1/knowledge/documents` | فهرست و بارگذاری سند |
| GET | `/api/v1/knowledge/search?q=...` | جست‌وجوی دانش نشست |
| DELETE | `/api/v1/knowledge/documents/{id}` | حذف سند |
| GET | `/api/v1/agents/plans` | فهرست طرح‌های عامل |
| POST | `/api/v1/agents/plans` | ثبت برنامه چندمرحله‌ای در انتظار تأیید |
| POST | `/api/v1/agents/plans/{id}/approve` | تأیید صریح برنامه |
| POST | `/api/v1/agents/plans/{id}/execute` | اجرای گام‌های مجاز پس از تأیید |
| DELETE | `/api/v1/agents/plans/{id}` | لغو برنامه تأییدنشده/تأییدشده |
| GET | `/api/v1/account/export` | خروجی JSON داده‌های نشست |
| DELETE | `/api/v1/account/data` | حذف همه داده‌ها با هدر تأیید |

## نمونه درخواست چت

```json
{
  "message": "این سند را خلاصه کن",
  "category": "general",
  "conversation_id": null,
  "deep_think": false,
  "engine_id": "offline-core"
}
```

`engine_id` اختیاری است. شناسه‌های قابل انتخاب از `/api/v1/engines` یا `/api/v1/models` می‌آیند؛ هر شناسه‌ای که در Backend پیکربندی نشده باشد با 422 رد می‌شود.

## رویدادهای SSE

- رویداد آغاز: `conversation_id`, `engine_id`, `task_class`, `resource_profile`, `knowledge_sources`
- قطعه پاسخ: `content`
- پایان: `done: true`
- خطای موتور: `error` و `code`

## تأیید و حذف

اجرای عامل نیازمند وضعیت `approved` است. حذف همه داده‌های نشست نیازمند هدر زیر است:

```text
X-ASHA-Confirm-Delete: DELETE-MY-DATA
```

این endpoint فقط داده‌های شناسه نشست معتبر درخواست‌کننده را حذف می‌کند.
