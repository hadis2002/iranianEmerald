# Current handoff — 2026-12-21

Baseline: clean `9d8b45d`; prior development stopped after QA build 14. Read AGENTS.md, README.md, docs/REQUIREMENTS.fa.md and the current section at the top of TODO.fa.md before continuing.

Production/local main containers have only been inspected. No production migration, seed, volume deletion, payment or deployment is authorized or performed. Use disposable QA containers with source copied from a read-only mount. The old `iranianemerald-backend` image lacks Pillow; use `ieaudit-api14` for the baseline, then rebuild with current requirements for delivery.

This phase is IN_PROGRESS. Do not equate historical 148 API / 113 Chrome results with current verification. New private negotiation, complete Incoterms and smart entry requirements must be tracked separately from the prior 78-item checklist.

## Current task after the requested progress report

The authoritative checklist is the first section of TODO.fa.md: 140 acceptance checks; 60 verified (42.86%), including scoped pre-existing API functionality rerun this session. Historical checklists remain under the history heading. Count only checked ✅ and 🟢 rows, not test cases or source-file counts.

Latest actual runs: baseline 148 passed/25.56s; previous regression 148 passed/25.66s; new negotiation suite 15 passed, 1 failed/5.72s. The failed attachment test supplies JPEG bytes from tests.evidence.receipt_bytes under a PNG filename; correct the fixture to .jpg, preserve validation, rerun. The most recent finalized-room guard has not yet been rerun. Do not mark the entire suite as passing.

npm ci failed on the existing @rolldown/pluginutils lock mismatch. npm install --ignore-scripts --no-fund --no-audit succeeded (1151 packages) and changed package-lock.json. Host Node 24.11 is below Nuxt 4.7.1 engine requirements. Use a suitable Node runtime and run build/ci/audit. No latest frontend build, browser run or migration has passed yet.

Next: finish negotiation Vue page/composable, reconnect and history, links in customer/admin panels, Incoterms UI. PurchaseEntry, shop route, IncotermFields and four-language negotiation copy exist but are untested. Continue all master requirements after this milestone; voice/AI are not implemented. No main container, main database or existing Docker volume has been modified.


## Milestone 2026-12-21T10:35:56+00:00

Verified: 63/140 (45.00%).
Evidence: docs/qa/negotiation21.txt: 16 passed در 6.78s؛ docs/qa/backend21.txt: 164 passed در 42.25s. بررسی صریح مدیر، قفل نهایی و اعتبارسنجی فایل گذشت. رابط اتاق هنوز تست نشده است.
Current: تکمیل و آزمون رابط چهارزبانه مذاکره و رفع وابستگی‌های آسیب‌پذیر
Next: Build در Node 22.24 و اجرای مرورگر روی QA مجزا؛ سپس صوت و AI


## Milestone 2026-12-21T10:46:28+00:00

Verified: 64/140 (45.71%).
Evidence: Build Nuxt در Node 22.24 موفق؛ audit npm صفر یافته. مرورگر: ورودی سه‌گزینه‌ای هر چهار زبان موفق؛ مذاکره در انتظار همگام‌شدن تأیید طرف مقابل شکست خورد (4 passed / 1 failed). کنترل Backend درست 409 می‌دهد؛ تست و صف refresh رابط اصلاح شدند و نیازمند تکرارند. تماس LiveKit نوشته شده ولی هنوز تست نشده است.
Current: اصلاح هم‌زمانی تازه‌سازی رابط مذاکره و افزودن تماس LiveKit خودمیزبان
Next: بازآزمایی مرورگر مذاکره و تماس؛ تکمیل فرم مرحله‌ای و صف AI


## Milestone 2026-12-21T10:56:34+00:00

Verified: 64/140 (45.71%).
Evidence: docs/qa/backend21-patched.txt: 166 passed. فرم درخواست به چهار مرحله با ذخیره نشست و مرور تبدیل شد و FoodFacts آکاردئون دارد؛ این دو هنوز آزمون مرورگری نشده‌اند. یافته‌های امنیتی Python در حال رفع و سنجش مجدد است.
Current: تست تماس صوتی محلی، رفع وابستگی‌های Python و آزمون فرم مرحله‌ای
Next: تأیید مرورگری مذاکره و صوت، سپس صف مستقل AI و اسناد باقی‌مانده


## Milestone 2026-12-21T10:58:35+00:00

Verified: 66/140 (47.14%).
Evidence: docs/qa/browser21-negotiation-r4.txt: 6 passed. تماس روی LiveKit خودمیزبان QA با میکروفون مصنوعی و bytesReceived صوت غیرصفر در هر دو Chrome، mute و leave گذشت. این نتیجه کیفیت واقعی میکروفون، TURN و اتصال داخل/خارج ایران را اثبات نمی‌کند. پیام صوتی و ضبط/AI هنوز تکمیل نشده‌اند.
Current: تکمیل فرم مرحله‌ای، بررسی هشت ترکیب رابط و آماده‌سازی Worker مستقل AI
Next: رگرسیون فروش‌ها و فرم جدید، سپس رونویسی/ترجمه محلی و اسناد باقی‌مانده


## Milestone 2026-12-21T11:14:45+00:00

Verified: 68/140 (48.57%).
Evidence: docs/qa/browser21-workflows.txt و collaboration21.txt. Consent، ویرایش نسخه‌دار و کنترل اعداد تست شدند؛ اجرای مدل واقعی و کیفیت چهار زبان هنوز تأیید نشده است. 8GB RAM و 4 CPU برای Docker مشاهده شد؛ سرویس‌های QA محدودیت منابع دارند.
Current: راه‌اندازی و آزمون واقعی Worker، Ollama و Whisper در QA مستقل
Next: آزمون مدل واقعی، رابط چهارزبانه AI/پیام صوتی، مهاجرت و رگرسیون کامل
