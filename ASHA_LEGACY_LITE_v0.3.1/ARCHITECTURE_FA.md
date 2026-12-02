# معماری ASHA Legacy Lite 0.3.1

```text
Tkinter GUI / CLI
       |
       v
Application Orchestrator (AshaApp)
       |---------------------|-----------------------|
       v                     v                       v
Intent Router          Language Engine          Document Adapter
(rule-based)           Interface                 (stdlib + optional pypdf)
       |                     |                       |
       |                OfflineCore                  +-- TXT / MD / CSV / JSON
       |                LocalOpenAI adapter          +-- DOCX read/write
       |                (loopback only)              +-- XLSX read/write
       |                                             +-- PDF text (optional)
       +-- Calculator
       +-- Memory (consented SQLite)
       +-- Workspace import / export
       +-- Text tools
       +-- CSV statistics
       +-- JSON validation
       |
       v
SQLite Store + Audit Metadata
```

## اصول

- هسته از موتور زبان مستقل است.
- حالت پیش‌فرض بدون مدل است و خودش را مدل هوش مصنوعی معرفی نمی‌کند.
- فرمان‌های طبیعی فارسی در این نسخه فقط برای چند intent قطعی و محدود اجرا می‌شوند.
- DOCX/XLSX از طریق ZIP و XML در کتابخانه استاندارد خوانده/ساخته می‌شوند.
- PDF فقط با افزونه اختیاری pypdf استخراج متن می‌شود؛ OCR موجود نیست.
- هیچ سند یا skill واردشده‌ای اجرا نمی‌شود.
- موتور محلی فقط با IP حلقه‌بسته، بدون پراکسی و بدون redirect قابل اتصال است.
- حافظه پایدار بدون رضایت فعال و محدود به ۳۰ روز نوشته نمی‌شود.
- نمونه‌های `/teach` داده ترجیحی هستند و مدل را آموزش نمی‌دهند.

## گام‌های توسعه بعدی

1. افزودن مجموعه آزمون طلایی برای هر فرمت سند و صحت استخراج.
2. افزودن adapter محلی استنتاج که روی SSE4.1 و RAM پایین جداگانه اندازه‌گیری شود.
3. افزودن PDF بهتر و OCR فقط به‌صورت افزونه اختیاری و resource-gated.
4. افزودن موتور تصویر و صوت مستقل، فقط برای سخت‌افزار مناسب.
5. طراحی مهارت‌های بسته‌بندی‌شده با manifest، checksum، مجوز و sandbox واقعی پیش از فعال کردن اجرای مهارت شخص ثالث.
