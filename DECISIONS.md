# DECISIONS.md — ASHA v0.3.1

**وضعیت:** پیشنهاد معماری برای نقد دوم Claude و تأیید مالک؛ نه مجوز پیاده‌سازی.  
**مرجع:** نقد مستقل Claude بر v0.2.0 در `ISSUES.md`.

## ADR-027 — استاندارد قراردادها (M-16)
**تصمیم:** JSON Schema Draft 2020-12 استاندارد canonical پنج قرارداد است. شبه-schema YAML نسخه 0.2 منسوخ است. تعاریف مشترک در `contracts/common.schema.json` و operation schemas در پنج فایل مستقل قرار می‌گیرند.  
**دلیل:** اعتبارسنجی ماشینی، `$ref` استاندارد، `if/then`, `oneOf` و format checks.  
**محدودیت:** JSON Schema شکل/ساختار را می‌سنجد؛ رفتار امنیتی runtime را اثبات نمی‌کند.

## ADR-028 — Principal و user_scope احرازشده (C-02, C-03)
**تصمیم:** principal و user_scope فقط از transport credential مورداعتماد تزریق می‌شوند؛ هیچ مقدار payload مرجع هویت نیست. Approval UI تنها principal مجاز برای تصمیم کاربر است. sandbox به loopback، socket/pipe سرویس ASHA و endpoint صدور grant دسترسی ندارد. اجرای بدون enforcement امن fail-closed است.

## ADR-029 — ApprovalRequest و action-bound grant (C-01, M-01, M-02, M-03)
**تصمیم:** Runtime ApprovalRequest را از skill/tool descriptorهای معتبر می‌سازد. Grant به action_id، skill/version/checksum، tool_ref اختیاری، target دقیق، permission set کامل و JCS input_sha256 متصل است. Runtime تمام این موارد را پیش از اجرا دوباره بررسی می‌کند. Wildcard و prefix scope در MVE ممنوع؛ تطابق target/scope دقیق است.

## ADR-030 — Atomic one-time grant consumption (C-04)
**تصمیم:** grant store محلی SQLite با تراکنش اتمی compare-and-set و synchronous=FULL نگهداری می‌شود. transition active→consumed پیش از اجرای skill/tool commit می‌شود؛ شکست اجرا grant را برنمی‌گرداند. consumed پس از restart باقی می‌ماند؛ active grants در restart باطل می‌شوند. nested toolها از execution_capability کوتاه‌عمر و run-bound استفاده می‌کنند.

## ADR-031 — Consent lifecycle (C-05)
**تصمیم:** ConsentRecord شامل purpose، types، scopes، operations، expiry و revocation است. grant/revoke/list تعریف می‌شوند. retrieve/list رضایت را در لحظه بررسی می‌کنند. revoke می‌تواند stop_new_writes، stop_retrieval یا delete_items اجرا کند. consent_ref از permission_grant_ref جداست.

## ADR-032 — Deletion manifest و lineage (C-06, C-07, M-09)
**تصمیم:** StorageComponentManifest ثابت و hashشده در release/deployment نگهداری می‌شود و حذف‌کننده نمی‌تواند اجزای آن را انتخاب/حذف کند. هر component فعال check مستقل می‌خواهد؛ unavailable یا present مانع verified است. update lineage_id مشترک و version جدید می‌سازد؛ delete همه نسخه‌ها و مشتقات آنلاین تحت مدیریت را حذف می‌کند. `secure_delete=ON` و WAL checkpoint(TRUNCATE) بهترین تلاش محلی‌اند، نه تضمین حذف forensic از backup، swap یا journal.

## ADR-033 — Session lifecycle (M-06, M-07)
**تصمیم:** session_start توسط orchestrator session_id تصادفی می‌سازد؛ idle پیش‌فرض 2h، absolute پیش‌فرض 24h، max 72h. هنگام startup، قبل از نخستین درخواست، sessionهای منقضی پاک‌سازی می‌شوند. قلم نشست از persistent retrieval/list جداست. فقط explicit remember همراه consent می‌تواند داده را به persistent memory منتقل کند.

## ADR-034 — State lifecycle و تغییر مجوز (M-08, m-03, m-06)
**تصمیم:** proposal_status، approval_state و execution_state مستقل‌اند. مدل نمی‌تواند approved/executed تنظیم کند. withdraw پس از approval، grant را revoke می‌کند. تغییر input/target/skill version/checksum/permissions در replan grant قبلی را نامعتبر می‌کند.

## ADR-035 — Update allow-list (M-11)
**تصمیم:** Memory update فقط content، tags، valid_until، confidence و sensitivity را تغییر می‌دهد؛ scope، provenance، consent، lineage، status و identifiers غیرقابل patch هستند.

## ADR-036 — Model registry immutable و تکامل محدود (M-12, M-13)
**تصمیم:** مدل‌های مجاز در allow-list ایستا و owner-approved release manifest هستند؛ Evolution API registry را نمی‌نویسد. `weight_adapter` و آموزش وزن خارج از دامنه MVE هستند. Skill package نمی‌تواند وزن/adapter یا magic bytes مدل حمل کند یا loader را صدا کند. Policy candidate فقط security tightening مجاز دارد؛ router_rule فقط مدل/runtime مجاز را انتخاب می‌کند.

## ADR-037 — Evaluation trust (M-14)
**تصمیم:** suiteهای الزامی در `benchmarks/suite_registry.json` نسخه‌دار و hashشده‌اند. evaluator مستقل report را با Ed25519 امضا می‌کند. PromotionApproval مالک به candidate hash، report hash و suite hash متصل است و مدت محدود دارد.

## ADR-038 — مواردی که صریحاً DEFERRED می‌مانند
- حذف forensic از backup، swap، filesystem journal و کپی‌های خارج Memory API؛ خارج از ادعای `verified`.
- network_access و external_side_effect؛ غیرفعال در MVE.
- وزن‌آموزی، fine-tuning، LoRA/adapter و registry write از طریق Evolution API؛ خارج از MVE.
- اجرای sandboxed code روی Windows 7؛ تا وقتی enforcement عملی روی دستگاه واقعی آزمون و تأیید نشده، غیرفعال.

## پرسش‌های مالک — بسته‌شده با تأیید صریح مالک

مالک پروژه در دستور v0.3.1 تأیید کرد که OQ-1 تا OQ-5 طبق گزینه‌های توصیه‌شده بسته شوند:
- OQ-1: `memory_policy` پیش‌فرض `off`؛ حافظه نشست فقط با opt-in صریح پس از disclosure.
- OQ-2: `sensitivity=secret` در MVE ممنوع.
- OQ-3: پروفایل نرمال‌سازی `fa_search_v1` تأیید شد؛ متن خام تغییر نمی‌کند.
- OQ-4: `action_id` توسط orchestrator با UUIDv4/CSPRNG ساخته و در چرخه عمل ثابت می‌ماند.
- OQ-5: grant یک‌بارمصرف به‌ازای هر action؛ `network_access` و `external_side_effect` در MVE غیرفعال.


## ADR-039 — N-01 exact approval binding
**تصمیم:** ApprovalRequest، ApprovalDecision و PermissionGrant یک `approval_binding_sha256` مشترک دارند. این digest با SHA-256 روی JCS/RFC 8785 از action_binding، permission set معتبر، descriptor_set_sha256 و presented_summary_sha256 محاسبه می‌شود. هنگام invoke ورودی واقعی دوباره canonicalize و hash می‌شود؛ هر اختلاف پیش از مصرف grant رد می‌شود.

## ADR-040 — N-02 canonical target v1
**تصمیم:** target در MVE فقط مسیر workspace-relative یا شناسه sandbox canonical است؛ absolute path، `.`/`..`، empty segment، backslash، drive/UNC، wildcard، prefix scope و encoded separator رد می‌شوند. Runtime باید Unicode NFC، decode سخت‌گیرانه، symlink resolution و containment زیر workspace root را اعمال کند.

## ADR-041 — N-03 sandbox capability channel
**تصمیم:** sandbox هیچ host socket، loopback، named pipe، Unix socket یا endpoint کشف‌پذیر ندارد. تنها مسیر ابزار یک anonymous pipe از پیش به‌ارث‌رسیده به capability broker خارج از sandbox است؛ این broker فقط execution_capability محدود به همان اجرا را می‌پذیرد. Approval UI و grant issuance خارج از این کانال‌اند.

## ADR-042 — N-04 consent duration
**تصمیم:** رضایت نوشتن حافظه با تعامل صریح کاربر صادر می‌شود؛ مدت پیش‌فرض و سقف آن 30 روز (2,592,000 ثانیه) است. مدت کوتاه‌تر مجاز؛ تمدید نیازمند تعامل جدید است. Schema default به‌تنهایی رضایت ایجاد نمی‌کند.

## ADR-043 — N-05 state transition table
**تصمیم:** جدول normative در `contracts/state_transition_table.json` تنها مرجع انتقال وضعیت proposal، approval و execution است. نقش مجاز هر انتقال و invariantها در فایل ثبت شده‌اند.

## ADR-044 — N-06 common envelope
**تصمیم:** تمام operationهای پنج قرارداد از `OperationRequestEnvelope` یا `OperationResponseEnvelope` مشترک استفاده می‌کنند. response باید request_id و trace_id درخواست را بازگرداند. principal فقط از transport context تزریق می‌شود.

## ADR-045 — N-07 trusted deletion authorization
**تصمیم:** مجوز حذف پایدار فقط پس از تعامل کاربر در approval_ui صادر می‌شود؛ هویت صادرکننده از authenticated transport principal استخراج می‌شود و در payload قابل ادعا نیست. مجوز یک‌بارمصرف و به user scope، هدف hashشده و manifest hash متصل است.

## ADR-046 — N-10 sandbox resource ceilings
**تصمیم:** هر اجرای sandbox سقف سخت wall time، CPU time، RAM، process count، open files، output bytes و temporary storage دارد. runtime روی عبور از هر سقف اجرا را می‌کشد؛ عدم امکان اعمال سقف به معنی fail-closed است.

## ADR-047 — Owner approval of OQ-1 through OQ-5
**تصمیم مالک:** توصیه‌های نسخه v0.3.0 برای هر پنج سؤال به تأیید مالک رسیده‌اند: (۱) memory_policy پیش‌فرض off؛ (۲) secret در MVE ممنوع؛ (۳) fa_search_v1؛ (۴) action_id با UUIDv4/CSPRNG در orchestrator؛ (۵) grant یک‌بارمصرف برای هر action و غیرفعال بودن network_access/external_side_effect در MVE.

## ADR-048 — Model registry candidates
**تصمیم:** Qwen3.5-0.8B و Qwen3.5-4B به‌عنوان نامزدهای Lite و Standard در registry ثبت می‌شوند؛ ثبت نامزد به معنی مجوز بارگذاری نیست. تا ثبت hash snapshot، آزمون runtime، بنچمارک سخت‌افزاری و تأیید مالک، `load_allowed=false` باقی می‌ماند.
