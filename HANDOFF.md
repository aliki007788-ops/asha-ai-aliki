# HANDOFF — ASHA v0.3.1 | 2026-12-02

## وضعیت

- نقد کامل Claude بر v0.2.0 در `ISSUES.md` ثبت شده است.
- v0.2.0 برای کدنویسی نامناسب اعلام شد؛ این بسته حداقل اصلاحات معماری/قراردادی را در v0.3.1 اعمال می‌کند.
- هفت Critical در سطح قرارداد پاسخ داده شده‌اند؛ آزمون runtime آن‌ها هنوز انجام نشده است.
- M-01 تا M-08 و M-10 تا M-16 بسته‌شده در سطح سند/schema هستند؛ M-09 به‌صورت محدود و با بخش DEFERRED باقی است.
- 14 مثال JSON ایجاد شده‌اند؛ EX-01 تا EX-14.
- پنج قرارداد اکنون JSON Schema Draft 2020-12 هستند؛ فایل‌های YAML شبه-schema نسخه 0.2 مرجع نیستند.
- هیچ کد اجرایی محصول تولید نشده است.

## Claude — نقد دوم مستقل

لطفاً بسته v0.3.1 را به‌عنوان یک بازبین مستقل بررسی کن. بازنویسی کل معماری ممنوع؛ فقط مواردی را گزارش کن که واقعاً مانع MVE هستند یا تناقض/حفره جدید ایجاد می‌کنند.

### 1) هفت Critical
- C-01: آیا JCS input digest و binding به action/skill/version/checksum/tool/target برای جلوگیری از تغییر ورودی بعد از تأیید کافی و دقیق است؟
- C-02: آیا user_scope صرفاً از authenticated transport context استخراج شده و payload spoof رد می‌شود؟
- C-03: آیا مدل principal و trust channel تعریف شده و بستن loopback/IPC برای sandbox عملی و fail-closed است؟
- C-04: آیا atomic compare-and-set، consume-before-execute، restart invalidation و concurrency rule replay را می‌بندند؟
- C-05: آیا ConsentRecord، revoke و اثر آن بر read/write/delete کامل‌اند؟
- C-06: آیا manifest مستقل و hashشده، تمام اجزای فعال را پوشش می‌دهد و unavailable را از verified جدا می‌کند؟
- C-07: آیا lineage delete و canary search نسخه‌های superseded و مشتقات online را پوشش می‌دهد؟

### 2) Majorها
- M-01..M-16 را به‌صورت شناسه‌به‌شناسه بررسی کن. به‌ویژه M-09 را فقط در محدوده ادعای حذف بررسی کن؛ بخش‌های forensic/out-of-band صریحاً DEFERRED هستند.
- بررسی کن schemaهای JSON واقعاً Draft 2020-12 معتبرند و `$ref`های مشترک قابل resolve هستند.
- بررسی کن operation envelopeها، required fields، enums، additionalProperties و شرط‌های if/then کافی‌اند.
- بررسی کن registry مدل و suite registry مسیر write غیرمجاز ندارند.

### 3) دوازده مثال ماشین‌خوان
- همه `contracts/examples/EX-01.json` تا `EX-14.json` را بررسی کن؛ حداقل 12 مورد لازم بود و دو مثال اضافه برای N-07 و N-10 نیز افزوده شده‌اند.
- payloadهای request/expected را نسبت به `$defs` مرجع اعتبارسنجی کن.
- مشخص کن کدام invariantها فقط در prose هستند و باید runtime test جدا داشته باشند.

### 4) پرسش‌های مالک
OQ-1 تا OQ-5 توسط مالک تأیید و در ADR-047 ثبت شده‌اند؛ تناقض احتمالی میان Master، Decisions و schemaها را گزارش کن، اما آن تصمیم‌ها را دوباره باز نکن مگر دلیل فنی بحرانی داشته باشی.

### خروجی مورد انتظار
1. جدول finding id / severity / file+pointer / evidence / minimal patch / MVE blocker.
2. حکم هر C-01..C-07: CLOSED / PARTIAL / OPEN.
3. حکم هر M-01..M-16: CLOSED / DEFERRED / OPEN.
4. نتیجه schema validation و examples؛ اگر اجرا نکردی، صریحاً بگو.
5. هر تناقض بین Master، Decisions، contracts، examples و registries.
6. مواردی که نیاز به تصمیم مالک دارند.

## ChatGPT — اقدام پس از نقد دوم

پس از دریافت نقد Claude، فقط patch حداقلی انجام شود. قراردادها و نمونه‌ها دوباره validate شوند. نسخه بعدی تا زمان تأیید مالک همچنان proposed باقی می‌ماند.

## مالک پروژه

- OQ-1 تا OQ-5 تأیید و ثبت شده‌اند؛ اقدام بعدی فقط نقد patchها و بررسی ناسازگاری باقی‌مانده است.
- تأیید نهایی v0.3.1 و اجازه شروع MVE.
- تصمیم درباره زمان فعال‌سازی code execution در Windows 7 پس از آزمون واقعی.


## Claude — patch review v0.3.1
لطفاً فقط patchهای N-01 تا N-07 و N-10 را بررسی کن؛ بازطراحی ممنوع است. متن کامل REVIEW_V0.3_CLAUDE در این bundle موجود نیست؛ این patchها طبق فهرست خلاصه ارسالی مالک اعمال شده‌اند. اگر متن کامل نقد دوم برای بررسی دقیق لازم است، صریحاً درخواستش کن و درباره مواردی که فقط خلاصه دارند حدس نزن.

بررسی‌های الزامی:
- N-01: verify digest binding از ApprovalRequest تا Decision/Grant/invoke و عدم امکان تغییر ورودی پس از کلیک.
- N-02: مسیرهای `..`، `../`, داخلی `a/../b`، absolute path، symlink escape، percent-encoded traversal و Unicode normalization.
- N-03: عدم تناقض between deny-host-IPC و capability pipe؛ broker خارج از sandbox و غیرقابل دسترسی از UI/grant issuance.
- N-04: consent پیش‌فرض/سقف 30 روز، shorter duration و اینکه schema default رضایت ایجاد نمی‌کند.
- N-05: کامل بودن state transition table و عدم transition غیرمجاز.
- N-06: envelope مشترک در تمام operationهای هر پنج schema، request/response correlation و payload refs.
- N-07: issuer فقط approval_ui از transport principal، one-time، target/manifest/user-scope binding و replay rejection.
- N-10: حدود منابع، kill-on-limit و fail-closed.
- Qwen3.5 registry entries: commit pin، license metadata، missing snapshot hash و `load_allowed=false` تا پایان hash/benchmark/owner approval.

خروجی: جدول patch id / CLOSED-PARTIAL-OPEN / schema pointer / evidence / runtime test still required. اجرای تست واقعی یا ادعای امنیت اجرا بدون runtime ممنوع؛ اگر schema validation را اجرا نکردی، صریحاً بگو.
