# مرجع API نسخه 0.1.0

تمام مسیرها در همین دامنه وب ارائه می‌شوند. مسیرهای نوشتنی Origin مرورگر را بررسی می‌کنند.

| Method | Path | شرح |
|---|---|---|
| GET | `/api/v1/health` | سلامت برنامه و وضعیت موتور |
| GET | `/api/v1/capabilities` | وضعیت واقعی قابلیت‌ها |
| GET | `/api/v1/models` | موتور واقعاً پیکربندی‌شده |
| POST | `/chat/stream` | چت استریم SSE و ذخیره پیام‌ها |
| GET | `/api/v1/conversations` | فهرست گفتگوهای نشست |
| POST | `/api/v1/conversations` | ایجاد گفتگو |
| GET | `/api/v1/conversations/{id}/messages` | بازیابی پیام‌های گفتگو |
| PATCH | `/api/v1/conversations/{id}` | تغییر عنوان گفتگو |
| DELETE | `/api/v1/conversations/{id}` | بایگانی گفتگو |
| GET | `/api/v1/memories` | فهرست حافظه‌های ذخیره‌شده |
| POST | `/api/v1/memories` | افزودن حافظه |
| DELETE | `/api/v1/memories/{id}` | حذف حافظه |
| GET | `/api/v1/skills` | فهرست مهارت‌ها و وضعیت آن‌ها |
| POST | `/api/v1/skills/calculator` | اجرای ماشین‌حساب امن |

## درخواست چت

```json
{
  "message": "سلام آشا",
  "category": "general",
  "conversation_id": null,
  "deep_think": false
}
```

## رویدادهای SSE

رویداد آغاز گفتگو:

```text
data: {"conversation_id":"...","meta":true}
```

قطعه متنی:

```text
data: {"content":"متن پاسخ"}
```

پایان:

```text
data: {"done":true}
```

خطای موتور با فیلد `error` ارسال می‌شود. کلید مدل و جزئیات محرمانه پیکربندی به مرورگر ارسال نمی‌شوند.
