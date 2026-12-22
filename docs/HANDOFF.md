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


## Milestone 2026-12-22T05:34:49+00:00

Verified: 71/140 (50.71%).
Evidence: docs/qa/backend22.txt؛ browser22-full.txt؛ collaboration21-actual.txt؛ worker21-permissions.txt. 9.2 فقط پردازش نمونه واقعی انگلیسی با VAD و سقف قطعه را تأیید می‌کند، کیفیت چندزبانه باز است. آرشیو و قالب PDF نوشته شده ولی Build اول به اتصال HTTP مخزن Debian شکست خورد؛ HTTPS جایگزین شد و تست نشده است.
Current: آزمون رابط AI و مدل CPU، رفع بازیابی کشورها و ساخت PDF چهارزبانه
Next: تست واقعی مدل متنی، بازرسی بصری PDF و تکرار آزمون‌های مرتبط


## Milestone 2026-12-22T06:03:08+00:00

Verified: 73/140 (52.14%).
Evidence: QA مستقل: 37 جدول تاریخی حفظ و 45 جدول داده در head بررسی شد؛ بازیابی شامل alembic_version، 46 جدول/33 رکورد تطبیق داشت. داده یا Volume اصلی تغییر نکرد. مدل Qwen3-1.7B Q8 CPU در برخی خروجی‌ها فارسی نادرست، حذف ارز/Incoterm یا تکرار مقدار داشت؛ guard خروجی را رد کرد، بنابراین 9.4 FAILED می‌ماند. PDF و Build پس از اصلاح در حال تکرارند.
Current: بازآزمایی PDF و Build اصلاح‌شده؛ آزمون رابط AI و هشت ترکیب زبان/تم
Next: تأیید بصری PDF نهایی، آزمون Chrome جدید، سیاست داده و تکمیل پنل‌ها


## Milestone 2026-12-22T06:24:26+00:00

Verified: 78/140 (55.71%).
Evidence: دانلود API و ثبات بایت‌های PDF برای پنج مسیر، چهار زبان و رسیدهای پرداخت/استرداد در تست واقعی گذشت. حافظه بایگانی از Snapshot و بدون خواندن قیمت/پروفایل جاری تولید می‌شود. RTL/LTR، لوگو، رنگ برند، جدول‌ها و footer در رندر Poppler بررسی شدند. CSV و سفارش مجدد API تأیید شدند؛ رابط این دو هنوز تست نشده و IMPLEMENTED باقی می‌ماند.
Current: Chrome: ویرایش AI، PDF، سفارش مجدد پنج مسیر، گزارش CSV و هشت ترکیب زبان/تم
Next: بستن خطاهای باقی‌مانده مرورگر و سنجش امنیت/کارایی؛ سپس ادامه شکاف‌های فنی چک‌لیست


## Milestone 2026-12-22T06:37:47+00:00

Verified: 78/140 (55.71%).
Evidence: docs/qa/browser22-otp.txt و build22-login.txt. API اصلی سالم بود؛ QA قبلاً EMAIL_ENABLED=false داشت. SMTP فقط به سرویس Mailpit مستقل QA وصل شد (127.0.0.1:18025)، بدون ارسال بیرونی و بدون تغییر ایمیل/داده محیط اصلی. نگاشت خطای delivery به متن دقیق چهارزبانه اصلاح شد. ورودی هوشمند تا mount غیرفعال و select شهر/استان در حالت loading غیرفعال می‌شود.
Current: بازآزمایی انتخاب شهر خارجی، ورود هوشمند و قیمت موبایل؛ سپس ادامه شکاف‌های فنی
Next: تأیید دوباره پنج مسیر و سفارش مجدد، تکمیل سیاست داده و رسانه/حمل


## Milestone 2026-12-22T06:46:02+00:00

Verified: 81/140 (57.86%).
Evidence: docs/qa/browser22-regression-r2.txt و browser22-batch.txt برای CSV/AI؛ real-email22-start.txt و پاسخ واقعی POST OTP. 18.6 به صفحات عمومی هشت ترکیب محدود است؛ 18.1/18.4 برای کل پنل‌ها باز می‌مانند. ایمیل تست خودکار فقط در Mailpit می‌ماند و گیرنده واقعی پیش‌نمایش صریح و محلی تنظیم شده است.
Current: تست حفاظت گیرندگان ایمیل پیش‌نمایش، هم‌زمانی PostgreSQL و تکمیل قابلیت‌های باقی‌مانده
Next: سیاست داده اتاق، راهنمای تحویل و QR پرداخت؛ سپس رگرسیون کامل


## Milestone 2026-12-22T10:45:41+00:00

Verified: 82/140 (58.57%).
Evidence: backend22-final-r2.txt، browser22-qr-delivery.txt، concurrency22.txt، SECURITY22.fa.md. SMTP Gmail موجود حفظ شد و فقط گیرنده‌های صریح پیش‌نمایش از آن استفاده می‌کنند. لینک HTTP LAN تست رندر/ورود است؛ صوت گوشی HTTPS نیاز دارد. Caddy محلی و SFU با node_ip وای‌فای و TURN/UDP آماده شده‌اند ولی پخش/relay هنوز تأیید نشده. Firewall محدود Windows به علت نبود Administrator تغییر نکرد. تصویر ارسالی کاربر و درخواست d2ef8b3b... اولویت تماس واقعی را مشخص کردند.
Current: اصلاح مسیر ICE از loopback به IP وای‌فای، HTTPS/WSS، انتخاب میکروفون، خطاهای مجوز و پخش صوت و تست خروجی واقعی audio در دو نشست
Next: تأیید پخش دوطرفه و reconnect/relay؛ ارائه URL و راهنمای دو نقش؛ سپس ادامه 20 ماژول


## Milestone 2026-12-22T11:05:21+00:00

Verified: 83/140 (59.29%).
Evidence: browser22-voice-extended.txt، browser22-lan-retail-r2.txt، backend22-voice-email-r2.txt، VOICE-TEST.fa.md. HTTPS و WSS با CA مستقل محلی فعال‌اند؛ هیچ Root CA به‌صورت خودکار در سیستم نصب نشد. تست مرورگر گواهی leaf را pin می‌کند. دستور ساخت فروشنده ابتدا توسط review رد شد؛ مالک سپس صریحاً «بله، فقط در QA و با ورود OTP» گفت و ساخت idempotent با OTP-required موفق شد. تنظیم SMTP اصلی و دو گیرنده صریح حفظ شد؛ هیچ Volume/DB اصلی تغییر نکرد.
Current: بررسی جفت ICE منتخب در TURN و تکمیل دانلود/درخواست بررسی داده؛ آزمون فیزیکی دو دستگاه با مالک
Next: بستن نتیجه TURN، تکمیل سیاست/کنترل داده، سپس باقی ماژول‌ها و رگرسیون کامل


## Milestone 2026-12-22T11:54:40+00:00

Verified: 84/140 (60.00%).
Evidence: backend22-media-full.txt، media22-backend.txt، whisper22-aac.txt، browser22-voice-relay-verified.txt. مدل ReviewedMedia منبع/مجوز/توضیح 4زبانه و مسیر محلی را الزام می‌کند؛ ویدیو قبل از کلیک منبع ندارد. 14.4 فقط دانلود و درخواست بررسی را پیاده کرده؛ تعیین مدت نگهداری و اجرای قانونی حذف هنوز نیازمند سیاست مالک است. دو شماره QA با درخواست صریح مالک و provider توسعه محدود به همان دو شماره فعال‌اند؛ رمز و OTP در گزارش ذخیره نشده. Gmail و داده‌های اصلی حفظ شدند.
Current: آزمون ویدیو با بارگذاری پس از کلیک، منشأ رسانه، تومان، کیبورد و دانلود/حریم داده در Chrome
Next: ثبت milestone پس از تست‌ها؛ گزارش پژوهش قیمت و سپس تست کامل امنیت/کارایی/آمادگی


## Milestone 2026-12-22T12:05:12+00:00

Verified: 85/140 (60.71%).
Evidence: مالک در پاسخ تست فیزیکی دو دستگاه تأیید کرد: بله، صدا در هر دو جهت شنیده می‌شود. browser22-media-note.txt پیام صوتی واقعی MediaRecorder با ورودی مصنوعی QA، رونویسی محلی، پخش و دانلود را تأیید می‌کند. این شاهد تماس محلی دو دستگاه است؛ تماس بین‌منطقه‌ای و تمام سیستم‌عامل‌ها تأیید نشده‌اند. داده و Gmail اصلی تغییر نکرده‌اند.
Current: رفع خطای تست داده رسانه، سپس تکمیل پیشنهادهای پژوهش قیمت مدیر
Next: تست رسانه چهارزبانه، پنل پژوهش و رگرسیون کامل


## Milestone 2026-12-22T12:08:17+00:00

Verified: 88/140 (62.86%).
Evidence: browser22-media-r3.txt بارگذاری ویدیو صرفاً با کلیک، منشأ و برچسب نمایشی در چهار زبان، نبود تصویر تأییدنشده در JSON-LD و نمایش تومان با quote ریالی را تأیید کرد. فایل ویدیو مصنوعی QA است و اصالت رسانه واقعی همچنان مانع مستقل است. research22-backend.txt دسترسی مدیر، منع مشتری، رد تاریخ آینده/URL دارای رمز، بررسی یکباره و عدم تغییر قیمت فعال را تأیید کرد؛ رابط پژوهش هنوز در حال انجام است.
Current: تکمیل رابط چهارزبانه پیشنهاد پژوهش و بررسی مستقل مدیر
Next: تست رابط پژوهش، بسته‌بندی مدیر و رگرسیون نهایی


## Milestone 2026-12-22T12:36:33+00:00

Verified: 89/140 (63.57%).
Evidence: browser22-research.txt: 8 passed و 1 خطای selector؛ browser22-research-r2.txt: چرخه واقعی ثبت، تأیید پژوهش و اصلاح در نسخه جدید موفق. قیمت فعال تغییر نکرد. accessibility22.json یافته‌های واقعی حفظ شده‌اند؛ Lighthouse اولیه زیر هدف است و 19.7 FAILED باقی می‌ماند تا آزمون موفق. تماس و SMTP حفظ شدند.
Current: رفع کنتراست، کنترل تو‌در‌تو، نام قابل‌دسترسی و بهینه‌سازی تصاویر LCP
Next: Build و تکرار axe/Lighthouse، فرم‌ها و مذاکره؛ سپس رگرسیون و آزمون بار


## Milestone 2026-12-22T12:50:21+00:00

Verified: 98/140 (70.00%).
Evidence: checkpoint-r2 آزمون واقعی آدرس/پروفایل، پیش‌نویس، مرور نهایی، زبان جلسه، حضور دو نقش و بازیابی پیام ارسالی حین قطع ارتباط را تأیید کرد. بسته‌بندی: ایجاد و ویرایش چهار نام، تصویر، مبلغ، وزن خالص/ناخالص، ابعاد، ظرفیت و ذخیره مجدد؛ modal با Tab/Escape و بازگشت focus موفق. رضایت دوطرفه و نشانگر ضبط در voice-note و suite collaboration تأیید شدند. یافته تک‌تم پژوهش به تنظیم localStorage پیش از بارگذاری مربوط بود و در تکرار نهایی بررسی می‌شود. failures22.txt دو پاسخ امن شکست زیرساخت؛ load22.txt بار محدود 8/32 هم‌زمان، نه ظرفیت نامحدود. Ruff22-final-r2 پاک و npm-audit22-final صفر است.
Current: تأیید آخرین اصلاحات کنتراست و آزمون کامل Chrome؛ سنجش مدل محلی بزرگ‌تر
Next: بستن شکست‌های باقیمانده، کارایی و مستندات تحویل


## Milestone 2026-12-22T12:59:51+00:00

Verified: 98/140 (70.00%).
Evidence: انتقال به درخواست مالک: docs/CONTINUE-ON-NEW-PC.fa.md دستور ادامه دقیق و موارد منتقل‌نشدنی را ثبت می‌کند. MASTER-PROMPT.fa.md و VOICE-REQUIREMENTS.fa.md اصل درخواست را برای سیستم جدید حفظ می‌کنند. backend22-final255.txt و accessibility22.json شاهد نهایی‌اند. هیچ ادعای موفقیت کامل برای browser22-final.txt یا مدل 4B وجود ندارد. اسرار واقعی در فایل‌های قابل commit پیدا نشدند؛ داده اصلی و Volumeها دست‌نخورده‌اند.
Current: ثبت checkpoint، commit و push برای ادامه روی سیستم دیگر
Next: آماده‌سازی QA جدید؛ تست کیفیت مدل 4B، Build آخر فونت/تصاویر، private matrix و E2E کامل و کارایی
