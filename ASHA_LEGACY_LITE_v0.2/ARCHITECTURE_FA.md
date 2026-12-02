# معماری نسخه 0.2.0

```text
Tkinter GUI / CLI
       |
       v
Application Orchestrator (AshaApp)
       |---------------------|
       v                     v
Skill Router             Language Engine Interface
       |                     |
       |                OfflineCore (default)
       |                LocalOpenAI adapter (optional)
       |
       +-- Calculator
       +-- Memory (consented SQLite)
       +-- Workspace text files
       +-- Text tools
       +-- CSV statistics
       +-- JSON validation
       |
       v
SQLite Store + Audit Metadata
```

## اصول
- هسته از موتور زبان مستقل است.
- حالت پیش‌فرض بدون مدل است و نباید پاسخ نمایشی را با هوش زبانی اشتباه گرفت.
- مهارت‌های داخلی فقط از مسیر dispatch شناخته‌شده اجرا می‌شوند؛ بارگذاری خودسرانه ماژول ممنوع است.
- حافظه پایدار بدون رضایت فعال ذخیره نمی‌شود.
- نمونه‌های `/teach` فقط داده زمینه‌ای برای موتور محلی‌اند و مدل را آموزش نمی‌دهند.
- مسیرهای توسعه بعدی: adapters چندمدلی، OCR/PDF/Office، صوت/تصویر، مهارت‌های ایزوله و ارتقای کنترل‌شده.
