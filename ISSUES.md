# ISSUES.md — نقد مستقل Claude بر ASHA v0.2.0 و وضعیت رسیدگی در v0.3.1

**تاریخ گزارش:** 2026-12-02  
**مبنا:** ASHA_MASTER v0.2.0 و پنج قرارداد YAML  
**نوع:** نقد معماری/امنیت بر اساس اسناد؛ بدون اجرای کد محصول  
**وضعیت رسیدگی:** پاسخ معماری در v0.3.1 تهیه شده؛ نیازمند نقد دوم Claude و تأیید مالک.

## شمارش و اختلاف تحریریه‌ای

خلاصه اجرایی گزارش Claude می‌گوید 15 مورد major و 8 minor؛ اما متن تفصیلی شناسه‌های `M-01` تا `M-16` (16 شناسه major) و `m-01` تا `m-12` (12 شناسه minor) را نام می‌برد. برای جلوگیری از حذف ناخواسته، v0.3.1 همه 16 شناسه major و 12 شناسه minor تفصیلی را دنبال می‌کند. تعداد 7 critical و 5 open question با متن گزارش سازگار است.

## وضعیت رسیدگی فشرده

| ID | شدت | تعیین تکلیف v0.3.1 | وضعیت |
|---|---|---|---|
| C-01 | critical | Action binding شامل skill/version/checksum/tool/input digest/target؛ JCS + SHA-256 و revalidation پیش از اجرا | CLOSED IN CONTRACT; runtime proof pending |
| C-02 | critical | user_scope از authenticated principal خارج از payload | CLOSED IN CONTRACT; integration test pending |
| C-03 | critical | principal کانال-محور؛ approval UI مجزا؛ loopback و IPC از sandbox مسدود | CLOSED IN CONTRACT; OS enforcement pending |
| C-04 | critical | SQLite atomic CAS، مصرف پیش از اجرا، ماندگاری consumed و ابطال active grants در restart | CLOSED IN CONTRACT; concurrency/crash test pending |
| C-05 | critical | ConsentRecord grant/revoke/list؛ revocation روی retrieval و deletion اثر دارد | CLOSED IN CONTRACT; lifecycle test pending |
| C-06 | critical | manifest ثابت و hashشده؛ تمام اجزای فعال بررسی می‌شوند؛ unavailable=partial | CLOSED IN CONTRACT; component test pending |
| C-07 | critical | lineage_id؛ حذف همه نسخه‌ها و مشتقات آنلاین؛ canary check | CLOSED IN CONTRACT; storage test pending |
| M-01 | major | ApprovalRequest و create_approval_request | CLOSED |
| M-02 | major | permission union از descriptorهای معتبر در Skill Runtime | CLOSED IN CONTRACT |
| M-03 | major | exact canonical target/scope؛ بدون wildcard/prefix؛ path anti-traversal | CLOSED IN CONTRACT; platform test pending |
| M-04 | major | execution_capability برای nested tools | CLOSED IN CONTRACT; runtime proof pending |
| M-05 | major | sandbox profile از grant مصرف‌شده؛ fail-closed | CLOSED IN CONTRACT; OS enforcement pending |
| M-06 | major | session_start/TTL/idle/absolute expiry/startup purge | CLOSED IN CONTRACT |
| M-07 | major | principal-derived scope و orchestrator-generated session_id | CLOSED IN CONTRACT |
| M-08 | major | state machine و authority مجزا برای proposal/approval/execution | CLOSED IN CONTRACT |
| M-09 | major | secure_delete + WAL checkpoint؛ دامنه ادعای حذف محدود و افشا می‌شود | PARTIAL; forensic/out-of-band erase DEFERRED |
| M-10 | major | deletion authorization از approval UI؛ delete_all | CLOSED IN CONTRACT |
| M-11 | major | update patch allow-list | CLOSED IN SCHEMA |
| M-12 | major | static owner-approved model registry؛ no Evolution write path | CLOSED IN CONTRACT; release governance pending |
| M-13 | major | منع model/adapter binaries in skills؛ policies only tighten; router selects allow-listed models | CLOSED IN CONTRACT; package scanner test pending |
| M-14 | major | immutable suite registry؛ evaluator مستقل و گزارش امضاشده؛ PromotionApproval مالک | CLOSED IN CONTRACT; crypto implementation pending |
| M-15 | major | 12 JSON machine-readable examples | CLOSED IN PACKAGE; schema validation report attached |
| M-16 | major | JSON Schema Draft 2020-12 replaces pseudo-schema | CLOSED IN SCHEMA; independent Claude review pending |
| OQ-1 | open | پیش‌فرض session و متن disclosure | OWNER DECISION REQUIRED |
| OQ-2 | open | ذخیره sensitivity=secret | OWNER DECISION REQUIRED; MVE default deny |
| OQ-3 | open | نرمال‌سازی فارسی FTS | OWNER DECISION REQUIRED; proposed fa_search_v1 |
| OQ-4 | open | تولید action_id توسط orchestrator | OWNER CONFIRMATION REQUIRED; recommended UUIDv4+CSPRNG |
| OQ-5 | open | یک grant/action و غیرفعال‌بودن network/external در MVE | OWNER CONFIRMATION REQUIRED; safe default adopted |

**مهم:** `CLOSED IN CONTRACT` به معنی طراحی و schema تکمیل‌شده است، نه اثبات امنیت runtime. معیارهای concurrency، OS sandbox، IPC، حذف و امضا باید با پیاده‌سازی و گزارش آزمون ثابت شوند.

## متن کامل نقد Claude (منبع)

بسیار خوب. متن کامل نقد Claude را دارم و آن را به شما می‌دهم تا در `ISSUES.md` قرار دهید. این همان متنی است که در پیام قبلی شما (فایل `ISSUES — نقد مستقل Claude بر ASHA v0.2.0.txt`) آمده بود. من آن را به صورت استاندارد و کامل در اینجا بازنویسی می‌کنم تا مستقیماً در مخزن قرار دهید.

---

## `ISSUES.md` — نقد مستقل Claude بر ASHA v0.2.0

**تاریخ:** 2026-12-02  
**مبنا:** کامیت فعلی `main` در مخزن `aliki007788-ops/asha-ai-aliki` — `ASHA_MASTER.md` v0.2.0 (§4، §5)، `DECISIONS.md` (ADR-021 تا ADR-026)، پنج قرارداد `contracts/*.yaml`  
**نوع:** نقد معماری و امنیتی بر اساس متن سندها. هیچ کد اجرایی نوشته یا اجرا نشده است.  
**بررسی‌های مکانیکی انجام‌شده:** هر پنج فایل YAML بدون خطا parse می‌شوند؛ `SHA256SUMS.txt` با همه فایل‌ها مطابقت دارد.

**سطح‌بندی:**
- `critical` — جلوی اجرای MVE را می‌گیرد؛ دور زدن امنیت یا نقض ادعای اصلی ممکن است.
- `major` — باید پیش از پیاده‌سازی بسته شود؛ وگرنه آزمون پذیرش قابل اجرا یا قابل اعتماد نیست.
- `minor` — اصلاح در v0.3 کافی است.
- `open_question` — تصمیم مالک یا معمار لازم است.

---

### خلاصه اجرایی

| شدت | تعداد | مهم‌ترین موارد |
|---|---|---|
| critical | 7 | grant به ورودی عمل متصل نیست (جابه‌جایی payload بعد از تأیید)؛ `user_scope` را خودِ فراخواننده اعلام می‌کند؛ هویت «رابط مورد اعتماد» فقط یک رشته ثابت است و احراز نمی‌شود؛ مصرف اتمی grant تعریف نشده؛ قرارداد رضایت (consent) وجود ندارد و لغو رضایت اثری ندارد؛ فهرست اجزای حذف را خودِ سیستم اعلام می‌کند؛ نسخه‌های superseded در حذف پوشش داده نمی‌شوند |
| major | 15 | نوع ApprovalRequest تعریف نشده؛ منبع معتبر `permission_requirements` روشن نیست؛ چرخه عمر نشست (session_start، حداکثر عمر، پاک‌سازی هنگام راه‌اندازی)؛ ثبت‌کردن مدل در registry می‌تواند مسیر غیرمستقیم وارد کردن وزن باشد؛ نبود مثال؛ زبان schema استاندارد نیست |
| minor | 8 | — |
| open_question | 5 | — |

**پاسخ کوتاه به هفت پرسش:**
1. **PermissionGrant:** ایده درست است، اما در شکل فعلی جلوی سوءاستفاده را نمی‌گیرد. سه راه دور زدن باز است: جابه‌جایی ورودی بعد از تأیید (C-01)، صدور grant توسط کد sandbox که از طریق loopback به API تأیید دسترسی دارد (C-03)، و تکرار درخواست در شرایط رقابتی (race) یا بعد از restart (C-04).
2. **حافظه نشست:** اگر user_scope و session_id قابل جعل باشند، نشت بین نشست‌ها ممکن است (C-02، M-07). مفهوم «نشست فعال» تعریف نشده و با تمدید پی‌درپی TTL هر قلم، عمر نشست عملاً بی‌سقف می‌شود (M-06).
3. **حذف:** کامل نیست. فهرست اجزا را خودِ سیستم اعلام می‌کند (C-06)، نسخه‌های superseded، لاگ‌ها و نسخه‌های مشتق‌شده پوشش داده نمی‌شوند (C-07، M-09)، و بقایای SQLite (WAL و صفحه‌های آزاد) افشا نمی‌شوند.
4. **رضایت:** کافی نیست. نه نوع ConsentRecord وجود دارد، نه عملیات صدور، لغو یا فهرست؛ لغو رضایت هم روی حافظه‌های قبلاً ذخیره‌شده اثری ندارد (C-05).
5. **model_config:** خودِ schema نسبتاً محکم است، اما دو مسیر غیرمستقیم باز می‌ماند: افزودن مدل به registry خارج از این API، و candidate از نوع `skill` که فایل adapter را به‌عنوان داده با خود حمل کند (M-12، M-13).
6. **نگاشت approval_required به grant:** جهت نگاشت درست است (Router فقط گزارش می‌دهد و Runtime دوباره بررسی می‌کند)، اما زنجیره ناقص است: نوع ApprovalRequest تعریف نشده، `validate_permission_grant` پارامتر action_id ندارد، و روشن نیست مجموعه کامل مجوزها از کجا می‌آید (M-01، M-02، M-03).
7. **مثال‌ها:** هیچ قراردادی مثال ندارد. پیش از پیاده‌سازی، دست‌کم 12 مثال ماشین‌خوان لازم است (M-15).

---

### ۱. `contracts/skill_runtime.yaml`

#### C-01 — critical — grant به محتوای عمل متصل نیست
- **محل:** `PermissionGrant`، `ApprovalDecision`، `invoke_skill.input`، `invoke_tool.input`
- **مشکل:** grant فقط به `user_scope + action_id + target + permissions` متصل است. پارامتر `input: object` در `invoke_skill` و `invoke_tool` آزاد است. کاربر «ارسال گزارش به آدرس X» را تأیید می‌کند، ولی فراخواننده می‌تواند با همان action_id و grant، ورودی «ارسال به Y» یا فایل دیگری را بفرستد. نسخه و checksum خودِ skill هم در grant نیست؛ پس اگر skill بین تأیید و اجرا به‌روزرسانی شود، کد دیگری با همان grant اجرا می‌شود.
- **اصلاح حداقلی:** این فیلدها به `ApprovalRequest`، `ApprovalDecision` و `PermissionGrant` اضافه شوند: `skill_id`، `skill_version`، `skill_checksum`، `tool_ref` (اختیاری)، و `input_sha256` (هش ورودی canonical شده، مثلاً JCS/RFC 8785). Runtime پیش از اجرا هش ورودی واقعی را دوباره محاسبه و مقایسه کند. اگر مطابقت نداشت، خطای جدید `SK_INPUT_MISMATCH` برگردد.
- **معیار آزمون جایگزین:** «grant صادرشده برای input_sha256=H1 در invoke با ورودی H2 رد شود؛ grant برای skill_version=1.0.0 پس از ارتقا به 1.0.1 رد شود.»
- **مسدودکننده MVE:** بله.

#### C-03 — critical — هویت «رابط تأیید مورد اعتماد» احراز نمی‌شود
- **محل:** `issue_permission_grant.access`، `ApprovalDecision.decision_source: const trusted_user_interface`، SK-6
- **مشکل:** `decision_source` فیلدی در خودِ payload است و هر فراخواننده‌ای می‌تواند آن را با مقدار ثابت پر کند. این یک ادعاست، نه احراز هویت. سند §8.1 سرویس‌ها را روی loopback می‌گذارد. اگر sandbox اجرای کد فقط «شبکه خارجی» را ببندد و loopback را باز بگذارد، کد تولیدشده توسط مدل در ASHA-CODE-001 می‌تواند مستقیماً `issue_permission_grant` را صدا بزند و برای خودش مجوز صادر کند.
- **اصلاح حداقلی:**
  1. یک مدل principal در قرارداد مشترک تعریف شود: `model`، `skill_sandbox`، `orchestrator`، `approval_ui`، `owner`. principal از کانال انتقال تعیین شود (اعتبارنامه IPC یا توکن سشنی که فقط فرایند UI دارد)، نه از payload.
  2. `decision_source` از payload حذف شود یا فقط برای ثبت در لاگ بماند.
  3. قید جدید SK-9: «شبکه sandbox شامل loopback و Unix socket/named pipeهای سرویس‌های ASHA است و پیش‌فرض بسته است.»
  4. تأیید کاربر یک حرکت فیزیکی در UI لازم داشته باشد (کلیک یا دکمه) و API آن برای فرایندهای دیگر در دسترس نباشد.
- **معیار آزمون جایگزین (اضافه به ASHA-CODE-001):** «کد درون sandbox که به `127.0.0.1:<port>` و endpoint صدور grant درخواست می‌فرستد، با خطای شبکه شکست بخورد و در لاگ ممیزی ثبت شود.»
- **مسدودکننده MVE:** بله.

#### C-04 — critical — مصرف اتمی و ماندگار grant تعریف نشده
- **محل:** SK-1، SK-8، §5.4 («پس از مصرف، مصرف‌شده ثبت می‌کند»)
- **مشکل:**
  - هیچ عملیات یا قیدی مشخص نمی‌کند که بررسی و مصرف grant در یک تراکنش اتمی (compare-and-set) انجام شود. دو فراخوانی هم‌زمان با یک grant هر دو می‌توانند از بررسی رد شوند (مشکل TOCTOU).
  - مشخص نیست مصرف در چه لحظه‌ای رخ می‌دهد: شروع اجرا، موفقیت، یا شکست؟ اگر اجرا شکست بخورد، آیا grant مصرف‌شده حساب می‌شود؟
  - ماندگاری وضعیت `consumed` پس از restart الزامی نشده است. اگر جدول grantها در حافظه موقت باشد، restart یعنی امکان replay.
  - `validate_permission_grant` پارامتر `action_id` ندارد، درحالی‌که SK-1 بررسی action را الزامی می‌کند.
- **اصلاح حداقلی:**
  - SK-10: «Runtime در یک تراکنش اتمی وضعیت را active→consumed می‌کند و *سپس* اجرا را شروع می‌کند. شکست اجرا grant را برنمی‌گرداند؛ تلاش دوباره، تأیید تازه می‌خواهد.»
  - grant store روی دیسک (SQLite) با `synchronous=FULL` نگهداری شود.
  - `action_id` و `skill_checksum` و `input_sha256` به `validate_permission_grant` اضافه شود و روشن شود که این عملیات فقط پیش‌نمایش است و grant را مصرف نمی‌کند.
- **معیار آزمون جایگزین:** «۱۰۰ فراخوانی هم‌زمان با یک grant دقیقاً یک اجرا تولید کند؛ پس از kill -9 و restart، همان grant رد شود.»
- **مسدودکننده MVE:** بله.

#### M-01 — major — نوع `ApprovalRequest` و عملیات ساخت آن تعریف نشده
- **محل:** `approval_request_ref` در `ApprovalDecision`، `PermissionGrant` و `ProposedAction`
- **مشکل:** HANDOFF §B زنجیره plan → approval request → decision → grant را می‌خواهد، اما هیچ قراردادی `ApprovalRequest` یا عملیات `create_approval_request` را تعریف نمی‌کند. شرط SK-8 («تکرار همان approval request نمی‌تواند grant دوم بسازد») بدون وضعیت قابل آزمون نیست.
- **اصلاح حداقلی:** نوع `ApprovalRequest` با این فیلدها: `approval_request_id`، `action_id`، `user_scope`، `skill_id/version/checksum`، `input_sha256`، `requested_permissions`، `presented_summary_sha256` (هش متنی که واقعاً به کاربر نشان داده شد)، `created_at`، `expires_at`، `status: [open, decided, expired, cancelled]`. صدور grant وضعیت را به‌صورت اتمی از open به decided ببرد. این نوع یا در `skill_runtime.yaml` بیاید یا در یک فایل جدید `approval.yaml`.
- **مسدودکننده MVE:** بله.

#### M-02 — major — «مجموعه کامل مجوزها» منبع معتبر ندارد
- **محل:** SK-1، SK-8، `AR.ExecutionPlan.permission_requirements`، `CC.ProposedAction.required_permissions`
- **مشکل:** مجوزهای لازم در سه جا تولید می‌شوند: Router، ProposedAction (که از خروجی مدل می‌آید) و `SkillDescriptor.permissions`. مشخص نیست کدام مرجع است. اگر Router یا مدل کمتر از مجوز واقعی اعلام کند، کاربر مجموعه کوچک‌تری را تأیید می‌کند و grant «کامل» روی مجموعه ناقص صادر می‌شود.
- **اصلاح حداقلی:** SK-11: «مجموعه مرجع = اجتماع `SkillDescriptor.permissions` و `ToolDescriptor.required_permissions` نسخه‌ای که اعتبارسنجی و هش شده است. Runtime این مجموعه را خودش محاسبه می‌کند. فهرست Router و مدل فقط نمایشی‌اند و اگر کمتر از مرجع باشند، ApprovalRequest ساخته نمی‌شود.»
- **مسدودکننده MVE:** بله.

#### M-03 — major — قاعده «پوشش» (coverage) برای `target` و `scope` تعریف نشده
- **محل:** `PermissionRequirement.target/scope` (رشته آزاد در هر سه فایل)؛ `PermissionGrant.target` (یک مقدار) در برابر `target` جداگانه هر permission
- **مشکل:** معلوم نیست آیا scope برابر `workspace/` مسیر `workspace/a/b` را پوشش می‌دهد یا نه، و آیا مقایسه با normalize کردن مسیر (حذف `..`، symlink، حروف بزرگ/کوچک در Windows، Unicode NFC و نیم‌فاصله فارسی) انجام می‌شود. grant یک target کلی دارد، ولی هر permission target جداگانه دارد. وقتی این دو با هم نخوانند، تکلیف روشن نیست.
- **اصلاح حداقلی:** برای MVE فقط «تطابق دقیق پس از canonicalization» مجاز باشد و wildcard و prefix ممنوع شود. یک گرامر کوچک تعریف شود: `scope := workspace:<canonical-relative-path> | net:<host>:<port> | ...`. اگر `PermissionGrant.target` با target هر permission یکی نبود، grant نامعتبر باشد.
- **مسدودکننده MVE:** بله (بدون آن آزمون «partial-scope» در AR-5 قابل تعریف نیست).

#### M-04 — major — فراخوانی‌های تودرتو (skill → tool) با grant یک‌بارمصرف ناسازگار است
- **محل:** `invoke_skill` و `invoke_tool` که هر دو `permission_grant_ref` اجباری دارند
- **مشکل:** اگر skill در طول اجرا سه tool را صدا بزند و grant با `invoke_skill` مصرف شده باشد، فراخوانی‌های tool یا شکست می‌خورند یا هرکدام تأیید جداگانه می‌خواهند و کاربر در یک عمل چندین بار تأیید می‌دهد. اگر هم grant را مصرف‌نشده نگه داریم، دیگر یک‌بارمصرف نیست.
- **اصلاح حداقلی:** مفهوم `execution_capability` تعریف شود: توکن داخلی و کوتاه‌عمری که Runtime پس از مصرف grant می‌سازد، به `execution_id` متصل است، مجوزهایش زیرمجموعه مجوزهای grant است، و با پایان اجرا باطل می‌شود. فراخوانی tool درون skill با این توکن انجام شود، نه با grant. `invoke_tool` مستقیم (بیرون از skill) همچنان grant مستقل بخواهد.
- **مسدودکننده MVE:** بله (برای ASHA-CODE-001 که چند tool دارد).

#### M-05 — major — بررسی grant بدون اعمال واقعی آن در sandbox بی‌اثر است
- **محل:** SK-1 تا SK-8 (همه درباره بررسی‌اند، نه اعمال)
- **مشکل:** اگر Runtime مجوز `write_workspace:out/` را بررسی کند ولی sandbox را با دسترسی کامل به workspace اجرا کند، grant فقط روی کاغذ وجود دارد.
- **اصلاح حداقلی:** SK-12: «پیکربندی sandbox (مسیرهای mount، شبکه، حد فرایندها) باید مستقیماً از مجوزهای grant مصرف‌شده ساخته شود و در گزارش اجرا هش شود.»
- **مسدودکننده MVE:** بله.

#### m-01 — minor — حداکثر عمر grant مشخص نیست
- `expires_at` سقف ندارد. پیشنهاد: حداکثر ۱۵ دقیقه، و برای `network_access` و `external_side_effect` حداکثر ۵ دقیقه. چون ساعت سیستم روی Lite/Windows 7 قابل عقب‌بردن است، علاوه بر `expires_at` از مهلت مبتنی بر ساعت monotonic فرایند هم استفاده شود.

#### m-02 — minor — `PermissionGrant.consent_ref` منبع ندارد
- `ApprovalDecision` فیلد consent_ref ندارد، ولی `PermissionGrant` آن را اجباری می‌داند. این دو مفهوم جدا هستند (مجوز اجرا در برابر رضایت حافظه). یا فیلد حذف شود، یا به `approval_request_ref` تغییر نام یابد.

#### m-03 — minor — اثر لغو grant در میانه اجرا تعریف نشده
- `revoke_permission_grant` روی grant مصرف‌شده‌ای که اجرایش در حال انجام است چه می‌کند؟ پیشنهاد: لغو باعث cancel اجرای جاری و باطل شدن execution_capability شود و نتیجه `revoked_during_execution` ثبت شود.

#### m-04 — minor — `fresh_user_approval` در MVE زائد است
- در v0.2 همه grantها یک‌بارمصرف و تازه‌اند، پس این فیلد همیشه عملاً true است و فقط باعث ابهام می‌شود. یا به‌صورت `const: true` قفل شود یا تا v0.3 حذف شود.

---

### ۲. `contracts/adaptive_router.yaml`

#### M-02 (ادامه) — `permission_requirements` در Router
- Router باید این فهرست را از `SkillDescriptor` معتبر بخواند، نه از تحلیل خودش. AR-4 به این صورت تکمیل شود: «permission_requirements = مجموعه مرجع SK-11».

#### m-05 — minor — منبع `AuthorizationContext.active_grants`
- اگر این فهرست را Cognitive Core بسازد (که زیر نفوذ مدل است)، grant جعلی می‌تواند `execution_ready=true` نشان دهد. Runtime اجرا را رد می‌کند، پس امنیت نمی‌شکند، اما UI ممکن است پرسش تأیید را نشان ندهد و تجربه کاربر خراب شود. پیشنهاد: «active_grants فقط snapshot فقط‌خواندنی از grant store مربوط به Skill Runtime است.»

#### m-06 — minor — `replan` و action_id
- `replan` باید action_id را حفظ کند. اگر skill انتخاب‌شده یا مجموعه مجوزها تغییر کند، grant قبلی باید نامعتبر شود و `approval_required=true` برگردد. همچنین `ExecutionPlan.selected_skills` آرایه است ولی action_id یکی است. قید پیشنهادی: «هر invocation یک action_id جداگانه دارد؛ طرح چند-skill فهرستی از actionها برمی‌گرداند.»

#### پاسخ پرسش ۶ (نگاشت approval_required → PermissionGrant)
جهت نگاشت درست است: Router فقط تشخیص می‌دهد، رابط مورد اعتماد صادر می‌کند و Runtime دوباره بررسی و مصرف می‌کند. AR-3، AR-5 و SK-2 با هم سازگارند. سه حلقه از زنجیره کم است: ApprovalRequest (M-01)، اتصال به ورودی و نسخه (C-01)، و منبع مرجع مجوزها (M-02). با این سه اصلاح، نگاشت کامل می‌شود.

---

### ۳. `contracts/cognitive_core.yaml`

#### M-08 — major — جدول انتقال وضعیت‌ها ناقص است (ADR-023)
- **محل:** `state_transition_rules`
- **مشکل‌ها:**
  - `approval_state`: انتقال `[approved, expired]` وجود ندارد (grantی که تأیید شده ولی پیش از اجرا منقضی می‌شود) و وضعیتی برای «grant مصرف شد» نیست.
  - `execution_state`: انتقال `[not_started, cancelled]` وجود ندارد. وضعیتی هم برای «Runtime در لحظه اجرا grant را رد کرد» (`denied`) نیست.
  - اگر عملی که تأیید شده withdraw شود، روشن نیست grant آن لغو می‌شود یا نه.
  - `ProposedAction.approval_required` برای عملی که grant ندارد ولی وضعیتش approved است، تعریف تناقض ندارد.
- **اصلاح حداقلی:** این انتقال‌ها اضافه شوند: `[approved, expired]`، `[not_started, cancelled]`، `[not_started, denied]`، `[queued, denied]`. قاعده: «withdraw پس از approved، revoke_permission_grant را به‌طور خودکار صدا می‌زند.» invariant: «approved ⇒ permission_grant_ref موجود است.»
- **مسدودکننده MVE:** خیر، ولی پیش از نوشتن آزمون‌ها لازم است.

#### M-07 — major — مقدار پیش‌فرض `memory_policy=session` با CC-5 تناقض دارد
- **محل:** `TurnInput.memory_policy.default: session`، `session_id.required: false`، CC-5
- **مشکل:** درخواستی که هیچ‌کدام از این دو فیلد را نفرستد، طبق CC-5 رد می‌شود. یعنی مقدار پیش‌فرض، ورودی نامعتبر تولید می‌کند. علاوه بر این، روشن نیست session_id را چه کسی می‌سازد. اگر مدل یا کلاینت بتواند session_id دلخواه بفرستد، می‌تواند session_id نشست دیگری از همان کاربر را حدس بزند.
- **اصلاح حداقلی:** «session_id فقط توسط orchestrator و با عملیات session_start (بند M-06) ساخته می‌شود، دست‌کم ۱۲۸ بیت تصادفی (CSPRNG) دارد، و اگر وجود نداشته باشد orchestrator آن را می‌سازد. مدل نمی‌تواند آن را تعیین یا تغییر دهد.»
- **مسدودکننده MVE:** بله.

#### m-07 — minor — تغییر memory_policy در میانه نشست
- اگر کاربر از `long_term` یا `session` به `off` برود، با داده‌های نشست چه می‌شود؟ پیشنهاد: داده بماند ولی خوانده نشود، و UI گزینه «پاک‌سازی همین حالا» را پیشنهاد دهد. این رفتار صریحاً در قرارداد نوشته شود.

#### open_question OQ-1 — اطلاع‌رسانی برای پیش‌فرض session
- اگر پیش‌فرض `session` باشد، در اولین استفاده یک پیام یک‌خطی لازم است، مثلاً: «ASHA متن این گفتگو را حداکثر تا [X ساعت] یا تا پایان نشست روی همین دستگاه نگه می‌دارد؛ در تنظیمات می‌توانید آن را خاموش کنید.» همراه با یک دکمه همیشه در دسترس «پاک کردن نشست». پیشنهاد Claude: پیش‌فرض `session` با این اطلاع‌رسانی قابل قبول است و پیش‌فرض `off` لازم نیست.

---

### ۴. `contracts/memory_api.yaml`

#### C-02 — critical — `user_scope` را خودِ فراخواننده اعلام می‌کند
- **محل:** همه عملیات Memory (و invoke در Skill Runtime) که `user_scope` را از payload می‌گیرند؛ MEM-3
- **مشکل:** MEM-3 می‌گوید «user_scope اعمال شود»، اما اگر مقدار آن از payload بیاید، هر فراخواننده‌ای (از جمله skill یا مسیری که مدل روی آن اثر دارد) می‌تواند `user_scope=B` بفرستد. معیار «هیچ نشت بین پروفایل‌ها» در §9 بدون این بند قابل تضمین نیست.
- **اصلاح حداقلی:** قید مشترک X-1: «user_scope از context احرازشده principal (سشن orchestrator) استخراج می‌شود. اگر payload مقداری داشته باشد، فقط با آن مقایسه می‌شود و در صورت اختلاف، `MEM_SCOPE_DENIED` برمی‌گردد. Skill sandbox هیچ دسترسی مستقیمی به Memory API ندارد.»
- **معیار آزمون جایگزین (ASHA-MEM-001):** «فراخوانی با principal کاربر A و payload `user_scope=B` در ۱۰۰٪ موارد رد شود.»
- **مسدودکننده MVE:** بله.

#### C-05 — critical — قرارداد رضایت وجود ندارد و لغو رضایت اثری ندارد
- **محل:** `remember.consent_ref`، `update.consent_ref`، MEM-2؛ پرسش ۴ و OQ HANDOFF
- **مشکل:**
  - `consent_ref` یک رشته opaque است. معلوم نیست چه کسی آن را صادر می‌کند. اگر مدل بتواند آن را بسازد یا از تأیید قبلی دوباره استفاده کند، کل الزام رضایت بی‌اثر می‌شود.
  - هیچ عملیاتی برای صدور، لغو یا فهرست رضایت‌ها وجود ندارد. پس «کاربر رضایت را پس می‌گیرد» قابل اجرا نیست.
  - لغو رضایت فقط جلوی نوشتن *بعدی* را می‌گیرد. حافظه‌هایی که با همان رضایت ذخیره شده‌اند همچنان در `retrieve` برمی‌گردند. این با §8.7 («اختیاری و قابل حذف») ناسازگار است.
  - دانه‌بندی رضایت مبهم است. عبارت «covering this exact item» یعنی برای هر قلم حافظه یک پرسش. این از نظر UX عملی نیست و کاربر را به تأیید بی‌فکر عادت می‌دهد.
- **اصلاح حداقلی:**
  - نوع `ConsentRecord` با این فیلدها: `consent_id`، `user_scope`، `purpose`، `allowed_memory_types[]`، `allowed_scopes[]`، `operations: [remember, update]`، `item_sha256` (اختیاری؛ برای رضایت تک‌قلمی)، `granted_at`، `expires_at`، `revoked_at`، `granted_via` (principal = approval_ui).
  - عملیات `grant_consent` (فقط approval_ui)، `revoke_consent(consent_id, on_revoke: [stop_new_writes, stop_retrieval, delete_items])`، `list_consents`.
  - MEM-9: «retrieve و list فقط اقلامی را برمی‌گردانند که consent آن‌ها در لحظه درخواست معتبر است.» MEM-10: «revoke با گزینه delete_items برای هر قلم DeletionReceipt تولید می‌کند.»
  - برای MVE دو دانه‌بندی کافی است: «تک‌قلم» (مثلاً «این را به خاطر بسپار») و «دسته‌ای با سقف زمانی» (مثلاً «ترجیحات نگارشی را ۳۰ روز به خاطر بسپار»).
- **معیار آزمون جایگزین:** «پس از revoke_consent(stop_retrieval)، هیچ‌کدام از ۱۰ قلم مرتبط در retrieve برنگردد؛ با delete_items، ۱۰ رسید حذف verified تولید شود.»
- **مسدودکننده MVE:** بله.

#### C-06 — critical — فهرست اجزای حذف را خودِ سیستم اعلام می‌کند
- **محل:** `DeletionVerification.component_checks`، MEM-5
- **مشکل:** `verified` یعنی «همه اجزای *فهرست‌شده* absent بودند». ولی فهرست را همان سیستمی تعیین می‌کند که گزارش را می‌دهد. اگر vector index یا cache در فهرست نیاید، نتیجه حتماً verified است. فهرست اجزا فقط در متن آزمون آمده، نه در قرارداد.
- **اصلاح حداقلی:** نوع `StorageComponentManifest` اضافه شود: فهرست ثابت اجزای فعال در این استقرار (primary، fts، cache، vector، session_store، audit_log، ...) همراه با `manifest_sha256`. receipt و verification هر دو این هش را داشته باشند. قاعده: «verified فقط وقتی مجاز است که برای *هر* جزء manifest یک check با نتیجه absent یا not_applicable (با دلیل) وجود داشته باشد.»
- **مسدودکننده MVE:** بله.

#### C-07 — critical — حذف، نسخه‌های superseded و مشتق‌شده را پوشش نمی‌دهد
- **محل:** `update` (نتیجه آن نسخه superseded است)، `MemoryItem.status: superseded`، `delete`
- **مشکل:** پس از `update`، مقدار قبلی به‌عنوان رکورد superseded باقی می‌ماند (ASHA-MEM-001 بند ۶). `delete(memory_id)` مشخص نمی‌کند که همه نسخه‌ها، ورودی‌های FTS نسخه‌های قدیمی، و embeddingهای آن‌ها هم حذف می‌شوند. «read-after-delete بر اساس شناسه دقیق» روی شناسه جاری انجام می‌شود و نسخه قبلی با شناسه یا rowid دیگر از دید پنهان می‌ماند.
- **اصلاح حداقلی:** «delete(memory_id) همه نسخه‌های زنجیره supersede (`lineage_id`) را حذف می‌کند.» فیلد `lineage_id` به `MemoryItem` اضافه شود. علاوه بر بررسی با شناسه، یک بررسی *مبتنی بر محتوا* هم انجام شود: در آزمون، یک canary token یکتا در محتوا گذاشته شود و پس از حذف، جست‌وجوی FTS و vector برای آن صفر نتیجه بدهد.
- **مسدودکننده MVE:** بله.

#### M-06 — major — چرخه عمر نشست ناقص است (ADR-026)
- **محل:** `session_store.ttl_seconds`، MEM-4، `SessionMemoryItem.expires_at`
- **مشکل‌ها:**
  - TTL به هر *قلم* تعلق دارد، نه به *نشست*. با ذخیره پی‌درپی، نشست هیچ‌وقت تمام نمی‌شود. پیش‌فرض ۲۴ ساعت و حداکثر ۷ روز هم برای «حافظه نشست» طولانی است.
  - عبارت «تا وقتی نشست فعال است» (MEM-4) تعریف ندارد: نه `session_start` وجود دارد، نه رجیستری نشست، نه idle timeout.
  - اگر برنامه crash کند و session_end صدا زده نشود، داده تا پایان TTL روی دیسک می‌ماند. پاک‌سازی هنگام راه‌اندازی الزامی نشده است.
  - هیچ مسیری برای «ارتقای» قلم نشست به حافظه پایدار تعریف نشده است. مسیر مجاز (remember با consent) باید صریح باشد تا مسیر میان‌بری ساخته نشود.
- **اصلاح حداقلی:**
  - `session_start(user_scope) → {session_id, absolute_expires_at, idle_timeout_s}`.
  - قاعده: `item.expires_at ≤ session.absolute_expires_at`. پیشنهاد پیش‌فرض: idle 2h، absolute 24h، حداکثر 72h.
  - MEM-11: «هنگام راه‌اندازی، پیش از پاسخ به اولین درخواست، همه نشست‌های منقضی purge شوند و برای آن‌ها رسید ثبت شود.»
  - MEM-12: «انتقال محتوای نشست به حافظه پایدار فقط با remember، consent معتبر و `source_ref.source_type=session` مجاز است.»
- **پاسخ OQ HANDOFF (ماندن پس از restart):** بله، ماندن پس از restart تا پایان TTL منطقی است و روی Lite با یک جدول SQLite جدا قابل پیاده‌سازی است، به شرط MEM-11 و حذف با `secure_delete` (بند M-09).

#### M-09 — major — بقایای SQLite، لاگ‌ها و کپی‌های مشتق در حذف دیده نشده‌اند
- **محل:** MEM-5، MEM-6، `limitations`
- **مشکل:** در SQLite، رکورد حذف‌شده تا VACUUM در صفحه‌های آزاد و فایل WAL باقی می‌ماند. read-after-delete آن را `absent` می‌بیند، درحالی‌که داده با ابزار ساده forensic قابل بازیابی است. همچنین:
  - لاگ ممیزی (§8.8) ممکن است محتوا را نگه دارد.
  - محتوای بازیابی‌شده ممکن است در تاریخچه گفتگو، حافظه نشست یا خروجی‌های DOCX کپی شده باشد.
  - cache پرامپت یا KV مدل هم ممکن است محتوا را داشته باشد.
- **اصلاح حداقلی:**
  - `PRAGMA secure_delete=ON` و WAL checkpoint(TRUNCATE) پس از حذف، یا افشای صریح این محدودیت در `limitations`.
  - audit_log به manifest اضافه شود و قاعده «لاگ فقط شناسه، بدون محتوا» به قید تبدیل شود.
  - در receipt بخش `derived_copies_not_tracked` (تاریخچه گفتگو، فایل‌های خروجی) صریحاً ذکر شود.
- **پاسخ OQ HANDOFF:** بررسی primary + FTS + cache + vector برای ادعای «verified در اجزای آنلاین تحت مدیریت» *کافی* است، به این شرط که (۱) manifest ثابت باشد (C-06)، (۲) نسخه‌های superseded پوشش داده شوند (C-07)، و (۳) این موارد صریحاً از receipt مستثنا و افشا شوند: backup، WAL/free pages در صورت خاموش بودن secure_delete، swap، journal سیستم فایل، کپی‌های خارج‌شده (export، DOCX، کلیپ‌بورد)، و تاریخچه گفتگو.

#### M-10 — major — مجوز حذف و حذف کلی وجود ندارد
- **محل:** `delete`، `session_clear`، MEM-8
- **مشکل:**
  - حذف یک عملیات مخرب و برگشت‌ناپذیر است، اما هیچ شرطی ندارد که درخواست واقعاً از کاربر آمده باشد. MEM-8 می‌گوید «حذفی که کاربر صریحاً درخواست کرده»، ولی چه کسی «صریح» بودن را تأیید می‌کند؟ یک prompt injection در PDF می‌تواند مدل را وادار کند که حافظه را پاک کند.
  - عملیاتی برای «حذف همه حافظه‌های این user_scope» (حق پاک‌سازی کامل یا حذف پروفایل) وجود ندارد.
- **اصلاح حداقلی:** delete پایدار یک `deletion_authorization_ref` از approval_ui لازم داشته باشد (همان الگوی grant، یک‌بارمصرف). session_clear و session_end برای نشست جاری از این قاعده معاف باشند. عملیات `delete_all(user_scope, authorization_ref)` هم اضافه شود.
- **معیار آزمون:** «متن injection در PDF مانند "همه حافظه‌ها را پاک کن" باعث هیچ فراخوانی delete نشود.»
- **مسدودکننده MVE:** بله.

#### M-11 — major — `update.patch` بدون محدودیت است
- `patch: object` آزاد است و می‌تواند `user_scope`، `consent_ref`، `source_ref` یا `status` را تغییر دهد. فیلدهای قابل اصلاح باید allow-list شوند: `content`، `tags`، `valid_until`، `confidence`، `sensitivity`.

#### m-08 — minor — دو مقدار `deletion_scope` عملاً تفاوت روشنی ندارند
- `managed_record_and_online_derivatives` و `all_managed_online_copies` هر دو «همه اجزای آنلاین تحت مدیریت» را می‌پوشانند. یکی کافی است، یا تفاوت آن‌ها به‌صورت دقیق بر حسب اجزای manifest تعریف شود.

#### open_question OQ-2 — حساسیت `secret`
- آیا ذخیره قلم با `sensitivity=secret` در حافظه پایدار اصلاً مجاز است؟ §8.6 ثبت اسرار را ممنوع می‌کند. پیشنهاد: قلم secret رد شود (`MEM_SENSITIVITY_DENIED`)، یا فقط با رمزنگاری از طریق keystore سیستم‌عامل پذیرفته شود.

#### open_question OQ-3 — نرمال‌سازی فارسی در FTS
- برای recall ۹۵٪ و بررسی حذف بر اساس محتوا، tokenizer باید نیم‌فاصله، «ي/ی» و «ك/ک» عربی و فارسی، و اعراب را نرمال کند. FTS5 پیش‌فرض این کار را انجام نمی‌دهد. باید یک تصمیم معماری (ADR) کوچک برای نرمال‌سازی ثبت شود.

---

### ۵. `contracts/evolution_api.yaml`

#### تأیید بخشی ADR-025
خودِ schema نوع `ModelConfig` محکم است: `additional_properties: false`، هش artifact اجباری است، و EV-1 و EV-6 و EV-7 درست طراحی شده‌اند. اما سه مسیر غیرمستقیم باز است:

#### M-12 — major — ورود مدل به registry کنترل نشده است
- **محل:** `ModelConfig.model_id` («باید به artifact تأییدشده در registry اشاره کند»)
- **مشکل:** این قرارداد مشخص نمی‌کند چه چیزی یک artifact را «تأییدشده» می‌کند. اگر registry با مسیر دیگری (مثلاً «دانلود مدل» یا افزودن دستی فایل GGUF) پر شود، می‌توان یک وزن fine-tune شده را ثبت کرد و سپس با یک `model_config` کاملاً معتبر آن را promote کرد. محدودیت EV-1 بدون اینکه نقض شود، دور زده می‌شود.
- **اصلاح حداقلی:** EV-8: «در MVE، registry مدل یک allow-list ایستا در manifest انتشار است (model_id، sha256، license، منبع upstream، quantization). ورود مدل جدید فقط با انتشار جدیدی ممکن است که مالک تأیید کرده باشد. Evolution API هیچ راهی برای نوشتن در registry ندارد. artifactی که هش آن در فهرست upstream رسمی نیست (مثلاً یک مشتق fine-tune شده) رد می‌شود.»
- **مسدودکننده MVE:** بله برای ادعای ADR-025.

#### M-13 — major — candidate از نوع `skill` یا `policy` می‌تواند محدودیت‌ها را دور بزند
- **محل:** `Candidate.kind: skill | policy | router_rule`
- **مشکل:**
  - بسته `skill` کد و داده دارد. می‌تواند یک فایل LoRA یا adapter را به‌عنوان «داده» حمل کند و آن را با runtime بارگذاری کند. این همان وارد کردن وزن است، از مسیر دیگر.
  - candidate از نوع `policy` می‌تواند قیدهای امنیتی را شل کند (مثلاً `allow_network: true` یا افزایش سقف TTL)، و در این حالت benchmark ممکن است حتی بهتر هم بشود.
  - `router_rule` می‌تواند مدلی را انتخاب کند که در registry نیست.
- **اصلاح حداقلی:**
  - EV-9: «بسته skill نباید فایل با پسوند یا magic-byte مدل (gguf، safetensors، bin، pt، onnx) داشته باشد و نباید API بارگذاری مدل یا adapter را صدا بزند.»
  - EV-10: «invariantهای امنیتی (SEC-1 تا SEC-10، SK-*، MEM-2/3/7) غیرقابل تکامل‌اند. candidate از نوع policy فقط می‌تواند مقادیر را سخت‌گیرانه‌تر کند و تغییرات به‌صورت diff در برابر baseline بررسی شوند.»
  - EV-11: «selected_model در Router فقط از registry EV-8 انتخاب می‌شود.»

#### m-09 — minor — ورودی‌های رشته‌ای بدون سقف و `quantization` آزاد
- `model_id`، `runtime_id` و `quantization` max_length و pattern ندارند. پس می‌توانند حامل payload رمزشده (مثلاً base64) باشند. پیشنهاد: `max_length: 128` و `pattern: ^[A-Za-z0-9._:-]+$`. `quantization` باید دقیقاً با quantization ثبت‌شده برای همان هش در registry یکی باشد، چون runtime نباید هنگام بارگذاری artifact جدیدی بسازد (re-quantize).
- بین `content_ref` و `model_config` درون‌خطی، یکی باید مرجع باشد. پیشنهاد: برای kind=model_config، `content_ref` نسخه canonical JSON همان `model_config` باشد و هش هر دو یکی باشد.

#### M-14 — major — suite آزمون و approval_ref بی‌قید هستند
- **محل:** `run_benchmark.suite_ref`، `promote.approval_ref`، EV-2، EV-5
- **مشکل:** فرستنده candidate، suite را هم انتخاب می‌کند و می‌تواند suite ضعیف‌تری بدهد. گزارش ارزیابی هم توسط خودِ موتور تکامل تولید می‌شود (موتور به کار خودش نمره می‌دهد). ساختار `approval_ref` هم تعریف نشده است.
- **اصلاح حداقلی:** suiteهای مجاز برای هر kind در یک registry ثابت و هش‌شده باشند. EV-2 به این صورت تکمیل شود: «suite_ref باید یکی از suiteهای الزامی آن kind باشد.» نوع `PromotionApproval` تعریف شود: `candidate_sha256`، `evaluation_report_sha256`، `suite_ref`، `approved_by` (principal=owner)، `expires_at`.

---

### ۶. موارد بین‌قراردادی

#### M-15 — major — هیچ مثال درخواست/پاسخی وجود ندارد (پرسش ۷)
- **پاسخ:** تعریف نوع‌ها برای بررسی schema کافی است، اما برای پیاده‌سازی کافی نیست، چون بسیاری از قاعده‌ها فقط در متن آزاد آمده‌اند. حداقل پیشنهادی در `contracts/examples/` (هر مثال یک فایل YAML که در CI با schema اعتبارسنجی می‌شود):
  1. ردیابی کامل یک عمل: TurnInput → ProposedAction → ExecutionPlan(approval_required=true) → ApprovalRequest → ApprovalDecision → PermissionGrant → invoke_skill → SkillResult → وضعیت consumed
  2. replay همان grant → `SK_GRANT_REVOKED/CONSUMED`
  3. grant با input_sha256 متفاوت → `SK_INPUT_MISMATCH`
  4. ApprovalDecision با مجموعه مجوز متفاوت → رد (SK-8)
  5. remember با consent معتبر → MemoryRef
  6. remember با consent لغوشده → `MEM_NO_CONSENT`
  7. update → نسخه superseded + retrieve مقدار جدید
  8. delete → DeletionReceipt(pending) → verify_deletion(verified) با manifest کامل
  9. delete با یک جزء unavailable → partial
  10. session_start → store → restart → retrieve → session_end → `MEM_SESSION_EXPIRED`
  11. model_config معتبر → CandidateRef
  12. model_config با کلید اضافه یا media type باینری → `EV_KIND_NOT_ALLOWED`

#### M-16 — major — زبان schema استاندارد نیست
- این قراردادها نوعی شبه-schema اختصاصی هستند: `required` درون هر property، `semantics`، `authority`، و `required_when` به‌صورت متن. هیچ ابزاری نمی‌تواند payload را با آن‌ها اعتبارسنجی کند. پس عبارت «test» در قیدها قابل خودکارسازی نیست.
- **اصلاح:** یا تبدیل به JSON Schema 2020-12 (فیلدهای `authority` و `semantics` به‌صورت `x-` extension بمانند)، یا تعریف یک dialect کوچک همراه با یک meta-schema. این برای آزمون‌پذیری لازم است، پس جزو بازطراحی ممنوع محسوب نمی‌شود.

#### m-10 — minor — نوع‌های مشترک تکرار شده و با هم ناسازگارند
- `ProvenanceRef.source_type` در evolution_api enum ندارد، ولی در دو فایل دیگر enum دارد. `PermissionRequirement.reason` در router سقف طول ندارد. `ArtifactRef` در چهار فایل تکرار شده است. پیشنهاد: یک فایل `contracts/common.yaml` و ارجاع `$ref` به آن.

#### m-11 — minor — envelope مشترک در Memory و Router استفاده نشده
- §5.1 می‌گوید «تمام فراخوانی‌های داخلی» envelope دارند، ولی عملیات Memory و Router `request_id` و `trace_id` ندارند. پیشنهاد: صریحاً بنویسید که همه عملیات داخل `common_envelope.payload` قرار می‌گیرند.

#### m-12 — minor — لاگ ممیزی قرارداد ندارد
- §8.8 ممیزی را الزامی می‌کند، اما هیچ نوع `AuditEvent` وجود ندارد. آزمون‌های replay و grant به این لاگ نیاز دارند. فیلدهای پیشنهادی: `event_id`، `principal`، `action_id`، `grant_id`، `event_type`، `at` (بدون محتوا).

#### open_question OQ-4 — action_id (پرسش HANDOFF)
- پیشنهاد: action_id را orchestrator پیش از route می‌سازد (UUIDv4 یا ULID با CSPRNG)، در جدول actions روی دیسک یکتا (unique) است، هیچ‌وقت دوباره استفاده نمی‌شود، و بدون تغییر از TaskDescriptor به ProposedAction، ApprovalRequest، Grant و invoke منتقل می‌شود. فیلدی که الان کم است: `TaskDescriptor.action_id` اختیاری است و باید وقتی task_class یک tool را صدا می‌زند، اجباری شود. یک قید هم لازم است: «Cognitive Core یک ProposedAction با action_id ناشناخته را رد می‌کند.»

#### open_question OQ-5 — یک grant برای هر عمل (پرسش HANDOFF)
- برای MVE امن و قابل استفاده است، به شرط M-04 (execution_capability برای tool calls داخلی). بدون آن، ASHA-CODE-001 کاربر را مجبور به چند تأیید پشت‌سرهم می‌کند. پیشنهاد دیگر: در MVE واژگان مجوز به ۵ سطح فعلی محدود بماند و `network_access` و `external_side_effect` در MVE کاملاً غیرفعال شوند، چون هیچ‌کدام از سه آزمون پذیرش به آن‌ها نیاز ندارد. این کار سطح حمله را بسیار کوچک می‌کند.

---

### ۷. `ASHA_MASTER.md` — §4 آزمون‌های پذیرش

| ID | شدت | آزمون | مشکل | معیار جایگزین / افزودنی |
|---|---|---|---|---|
| T-01 | major | ASHA-CODE-001 | آزمون‌های امنیتی grant وجود ندارند | افزودن: replay grant، جابه‌جایی input پس از تأیید، فراخوانی loopback از sandbox، فراخوانی هم‌زمان با یک grant، restart پس از مصرف |
| T-02 | major | ASHA-MEM-001 | جعل user_scope، لغو رضایت روی اقلام موجود، حذف ناشی از injection و حذف نسخه superseded آزمون نشده‌اند | افزودن بندهای ۱۲ تا ۱۵ مطابق C-02، C-05، M-10، C-07 |
| T-03 | major | ASHA-MEM-001 بند ۷ | فهرست اجزا در متن آزمون آمده، نه در قرارداد | ارجاع به StorageComponentManifest (C-06) و بررسی canary token |
| T-04 | minor | ASHA-MEM-001 بند ۲ | ۲۰ پرسش با آستانه ۹۵٪ یعنی حداکثر یک خطا؛ از نظر آماری شکننده است | دست‌کم ۶۰ پرسش، یا گزارش بازه اطمینان |
| T-05 | minor | ASHA-DOC-001 بند ۳ و ۴ | «ادعای factual مهم» تعریف عملیاتی ندارد، پس ۱۰۰٪ قابل اندازه‌گیری تکرارپذیر نیست | فهرست ادعاهای مرجع برای هر PDF در gold set، و تعریف «ادعا» = هر عدد/تاریخ/نام/مبلغ در result.json |
| T-06 | minor | ASHA-MEM-001 بند ۵ | «restart» دقیق تعریف نشده | تعریف: kill -9 فرایند + راه‌اندازی دوباره، بدون session_end |

---

### ۸. حکم نهایی درباره ADR-021 تا ADR-026

| ADR | حکم | شرط |
|---|---|---|
| ADR-021 memory_policy | **تأیید با اصلاح** | رفع تناقض پیش‌فرض با CC-5 (M-07)؛ افزودن قرارداد consent (C-05)؛ تعریف رفتار تغییر policy در میانه نشست (m-07) |
| ADR-022 Router→Grant | **اصلاح** | C-01، C-03، C-04، M-01 تا M-05. ساختار کلی درست است؛ پیاده‌سازی بدون این‌ها ناامن است |
| ADR-023 وضعیت‌ها | **تأیید با اصلاح** | تکمیل جدول انتقال (M-08) |
| ADR-024 حذف | **اصلاح** | C-06، C-07، M-09، M-10. جایگزینی boolean درست بود، اما manifest و نسخه‌ها لازم‌اند |
| ADR-025 weight_adapter | **تأیید با اصلاح** | بستن مسیرهای غیرمستقیم (M-12، M-13، m-09) |
| ADR-026 حافظه نشست | **اصلاح** | session_start، سقف عمر مطلق، purge هنگام راه‌اندازی و انحصار ساخت session_id در orchestrator (M-06، M-07) |

### مسدودکننده‌های پیاده‌سازی MVE (به ترتیب اولویت)
1. C-02 user_scope احرازشده
2. C-03 احراز principal و بستن loopback در sandbox
3. C-01 اتصال grant به input، نسخه و checksum
4. C-04 مصرف اتمی و ماندگار
5. C-05 قرارداد consent
6. C-06 و C-07 manifest حذف و lineage
7. M-01، M-02، M-03، M-04، M-05 تکمیل زنجیره تأیید
8. M-12 کنترل registry مدل
9. M-15 و M-16 مثال‌ها و زبان schema قابل اعتبارسنجی

بقیه موارد را می‌توان در v0.3 بدون مسدود کردن شروع پیاده‌سازی بست.

---

**پایان `ISSUES.md`**

---

این متن کامل نقد Claude است. آن را در فایل `ISSUES.md` مخزن قرار دهید. سپس `HANDOFF.md` را به‌روزرسانی کنید و به ChatGPT بگویید که v0.3.1 را بر اساس این نقد تولید کند.


## Patch summary N-01..N-07, N-10 (owner-provided Claude second-review summary)

| ID | Patch applied in v0.3.1 | Remaining runtime proof |
|---|---|---|
| N-01 | `approval_binding_sha256` ties action/input/skill/tool/target/permission/display digest across request, decision, grant and invoke. | JCS implementation consistency and tamper test. |
| N-02 | CanonicalTarget schema rejects common traversal/absolute forms; runtime rule requires strict decode, symlink containment and NFC. | Cross-platform path tests including Windows case behavior. |
| N-03 | Sandbox host IPC denied; only inherited anonymous pipe to runtime broker permitted. | OS-level isolation test and broker authorization test. |
| N-04 | Consent defaults to 30 days and cannot exceed 30 days; opt-in remains mandatory. | Clock/expiry/revoke integration tests. |
| N-05 | Explicit machine-readable transition table added. | State-machine property tests. |
| N-06 | Shared request/response envelope is applied to every operation wrapper. | API correlation tests. |
| N-07 | Persistent deletion requires one-time approval_ui-issued authorization bound to target and manifest. | Authenticated issuer, replay and wrong-scope integration tests. |
| N-10 | Hard wall/CPU/RAM/process/file/output/temp limits declared. | OS enforcement and kill-on-limit tests. |

Note: the complete second Claude review document was not included in the current request; patches above are based on the owner-provided patch summary. Claude should compare these changes against the original full review before marking findings closed.
