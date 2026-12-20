# راهنمای اجرا و بازیابی

این راهنما با ساختار فعلی مخزن و نسخهٔ 0008_commerce نوشته شده است. فایل Compose موجود برای توسعه است. رمزهای نمونه، سرویس محلی ایمیل، پورت‌های عمومی و اتصال فایل‌ها را برای تولید به همان شکل استفاده نکنید.

## اجرای محلی

ابتدا مطمئن شوید مقصد پایگاه داده و محل فایل‌ها اختصاصی است. در پوشهٔ اصلی مخزن روی PowerShell اجرا کنید.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
docker compose config --quiet
docker compose build
docker compose up -d postgres redis mailpit
```

برای پایگاه **کاملاً جدید و خالی** قبل از شروع API و worker می‌توان از مسیر زیر استفاده کرد. این مسیر فقط PostgreSQL را می‌پذیرد، وجود جدول یا view در اسکیمای مقصد را رد می‌کند و بدون seed جدول‌ها را در یک تراکنش می‌سازد. در development اجرای خود API می‌تواند دادهٔ نمونه بسازد. محیط production چنین کاری نمی‌کند و برای ایجاد امن مدیر و اطلاعات پایه به فرایند مستقل نیاز دارد.

```powershell
docker compose run --rm --no-deps backend python -m app.bootstrap_empty
```

برای پایگاه **موجود** پیش از ارتقا نسخهٔ پشتیبان بگیرید. ابتدا فقط وضعیت را بخوانید.

```powershell
docker compose run --rm --no-deps backend alembic current
docker compose run --rm --no-deps backend alembic heads
```

اگر نسخهٔ فعلی 0006_email_lang_source یا 0007_sales و اسکیمای آن تأیید شده است، ابتدا روی نسخهٔ بازیابی‌شده تمرین کنید. اگر نسخه خالی است، ادامه ندهید. مهاجرت اولیهٔ قدیمی فقط SELECT 1 است و برخی پایگاه‌ها با create_all ساخته شده‌اند. مسئول دیتابیس باید ساختار واقعی شامل ستون‌ها، نوع، پیش‌فرض، ایندکس و کلیدها را با نسخه‌های قبلی تطبیق دهد و اختلاف‌ها را جداگانه حل کند. ثبت نسخه با stamp بدون احراز برابری ساختار خطر جا افتادن تغییرات دارد. دستور زیر برای پایگاه نسخه‌دار و بررسی‌شده است.

```powershell
docker compose run --rm --no-deps backend alembic upgrade 0008_commerce
docker compose run --rm --no-deps backend alembic current
docker compose up -d
docker compose ps
Invoke-RestMethod http://localhost:8000/health
Invoke-RestMethod http://localhost:8000/ready
```

API و worker را در محیط عملیاتی پیش از مهاجرت متوقف یا از مسیر نوشتن خارج کنید. پاسخ ready اتصال Redis و قابل خواندن بودن ستون‌های جدید را می‌سنجد. سلامت تحویل ایمیل، صحت نرخ و امکان قانونی معامله باید جداگانه احراز شوند. تنظیمات کانال بسته‌های قدیمی، سفارش‌های باز بدون trade_json، اسناد تاریخی و تطبیق پرداخت‌های در جریان را پیش از پذیرش سفارش بررسی کنید. دربارهٔ این ردیف‌ها تصمیم مستند بگیرید. مهاجرت تاریخچه را حدس نمی‌زند.

## آزمون در محیط دورریختنی

از دیتابیس، کش، محل فایل و حساب‌های مجزا استفاده کنید. پیامک، تلگرام، ایمیل بیرونی، کلیدهای واقعی و ارسال پول را غیرفعال نگه دارید. برای تست‌های فروش نیاز به APP_ENV=test، داده‌های خالی اولیه با seed تست، بستهٔ مجاز برای هر بازار و شبکه و دارایی ساختگی دارید. در آزمایش از CRYPTO_ASSET=TEST، CRYPTO_NETWORK=sandbox، CRYPTO_ADDRESS=test-only-not-a-real-address و CRYPTO_CONFIRMATIONS=3 با CRYPTO_ENABLED=true استفاده شد. این مقادیر نباید وارد محیط فروش شوند. برای سنجش هم‌زمانی، اسکریپت فقط به localhost و پورت ۱۸۰۸۰ به‌علاوه شماره ساخت QA وصل می‌شود. از اجرا روی مقصد ناشناخته خودداری کنید.

```powershell
Set-Location backend
python -m pytest -q -p no:cacheprovider --tb=short
Set-Location ../frontend
npm ci
npm run build
$env:PLAYWRIGHT_BASE_URL='http://localhost:13012'
$env:NUXT_PUBLIC_API_BASE='http://localhost:18092'
$env:SALES_SANDBOX='1'
$env:QA_REVISION='12'
# Create a signed export fixture if starting with an empty test history.
npx playwright test sales.spec.ts --output=fixtures --workers=1 --reporter=list
$env:SALES_DOCUMENT_QA='1'
npx playwright test --workers=2 --output=full12 --reporter=list --timeout=75000
node scripts/audit-pages.mjs
node scripts/interaction.mjs
node scripts/submit-forms.mjs
Set-Location ..
node scripts/check-sales-concurrency.mjs
node scripts/bench-sales.mjs
```

این متغیرها ویژهٔ نشست تست هستند. پیش از اجرا، مالکیت پورت‌ها، خاموش بودن ارسال بیرونی، وجود دادهٔ ساختگی و مجزا بودن سرویس‌ها را بررسی کنید. ساخت‌های مرورگری باید Chrome نصب‌شده و آدرس داخلی صحیح Nuxt داشته باشند. اجرای تکراری روی محیط آزمایش سفارش و درخواست جدید می‌سازد. سنجش مقایسه‌ای measure-sales.mjs علاوه بر نسخهٔ مورد بررسی به نسخهٔ مبنا در ۱۳۰۰۷ و ۱۸۰۸۷ نیاز دارد. check-qa-rollout.py در شبکهٔ جدا با نام سرویس‌های QA۱۰ و QA۱۱ اجرا می‌شود.

### هماهنگی کد و تصویر

Compose کد API و worker را از خود تصویر می‌خواند. فقط مسیر uploads و دادهٔ GeoIP پایدار هستند. قبل از تغییر نسخه، از وجود وابستگی‌های همان نسخه در تصویر و اجرای مهاجرت روی نسخهٔ تمرینی مطمئن شوید. مسیر کد محلی نباید روی /app نسخهٔ قبلی قرار بگیرد. در این صورت پس از راه‌اندازی مجدد، ماژول‌های جدید با کتابخانه‌های قدیمی ترکیب می‌شوند. اجرای نسخهٔ قدیمی باید با تصویر و تنظیمات متناظر آن باشد. محیط توسعه می‌تواند هنگام شروع دادهٔ نمونه بسازد. آن را به پایگاه واقعی متصل نکنید.

### تنظیم دریافت وجه

پرچم زمان اجرا SALES_APPROVED مجوز مستقل فعال‌سازی تجاری است. مشخصات اولیه از تنظیمات سرور خوانده می‌شود. پس از نخستین ذخیرهٔ تأییدشده در پنل، رکورد نسخه‌دار دریافت وجه برای همان محیط ملاک است. تغییر مستقیم کلید در CMS مسدود است. قبل از تغییر، سفارش‌های باز و نرخ‌های معتبر را بررسی کنید. مقصد قدیمی در سند سفارش موجود باقی می‌ماند. غیرفعال‌کردن فروش برای نگهداری به‌تنهایی جای تطبیق تراکنش در جریان را نمی‌گیرد. اطلاعات خصوصی کیف پول را هرگز وارد نکنید.

## پشتیبان‌گیری و تمرین بازیابی

پیش از کار، مقصد جدید، فضای کافی و مجوز محدود ایجاد کنید. هم‌زمانی نسخهٔ پایگاه با فایل‌های ضمیمه مهم است. هنگام تهیهٔ نسخهٔ هماهنگ، نوشتن سفارش و بارگذاری را موقتاً متوقف کنید. نمونهٔ زیر از نام‌های توسعه استفاده می‌کند. در سرویس واقعی از تنظیمات همان محیط و مخزن رمزگذاری‌شدهٔ خارج از مخزن Git استفاده کنید.

```powershell
$stamp = Get-Date -Format yyyyMMdd-HHmmss
$backup = Join-Path $HOME "ie-backup-$stamp"
New-Item -ItemType Directory -Path $backup -ErrorAction Stop
docker compose exec -T postgres pg_dump -U damghan -d damghan -Fc -f "/tmp/$stamp.dump"
docker compose cp "postgres:/tmp/$stamp.dump" "$backup/store.dump"
docker compose cp backend:/app/uploads "$backup/uploads"
Get-FileHash "$backup/store.dump" -Algorithm SHA256
```

صحت خروجی هر مرحله و فایل‌های رسید و قرارداد را کنترل کنید. اگر مسیر ذخیره‌سازی متفاوت است همان مسیر واقعی را پوشش دهید. تنظیمات محرمانه باید جداگانه و با دسترسی محدود پشتیبان‌گیری شوند. نمونهٔ تمرین زیر را فقط در Compose مجزای بازیابی با مقصد خالی و بدون ارسال پیام اجرا کنید. نام تازه انتخاب شود و در صورت شکست ایجاد پایگاه ادامه ندهید.

```powershell
docker compose cp "$backup/store.dump" postgres:/tmp/rehearsal.dump
docker compose exec -T postgres createdb -U damghan rehearsal
if ($LASTEXITCODE -ne 0) { throw 'New database required' }
docker compose exec -T postgres pg_restore --exit-on-error --no-owner -U damghan -d rehearsal /tmp/rehearsal.dump
docker compose exec -T postgres psql -U damghan -d rehearsal -c "SELECT version_num FROM alembic_version"
```

با اتصال نسخهٔ مجزای برنامه به پایگاه بازگردانده‌شده و کپی فایل‌ها در مسیر متناظر، تعداد و مبالغ سفارش به تفکیک ارز، فایل‌های رسید، هش قرارداد، فاکتورها و وضعیت صف را با منبع تطبیق دهید. در تمرین محلی هم پایگاه و هم فایل‌های رسید QA بازگردانده و هش آن‌ها بررسی شد. هیچ نسخهٔ واقعی از اطلاعات مشتریان در تست استفاده نشد.

## پیش از انتشار و بازگشت

۱. از تصویر نسخه‌دار قبلی و نسخهٔ جدید، پشتیبان آزموده‌شده، لاگ بدون دادهٔ شخصی، TLS، مسیر خصوصی و ماندگار uploads، محدودیت حجم و بررسی امن فایل، rate limit، پایش و برنامهٔ پاسخ‌گویی اطمینان حاصل کنید. در توسعه امکان اجرای API بدون داده‌های واقعی فراهم است.

۲. مقادیر APP_ENV=production، APP_DEBUG=false، URLهای عمومی HTTPS، CORS محدود، SECRET_KEY و JWT_SECRET مستقل و قوی، اتصال خصوصی PostgreSQL و Redis، تنظیمات ارسال ایمیل با SMS_ENABLED=false و در صورت نیاز OAuth را در محل امن تنظیم کنید. هیچ عبارت بازیابی یا کلید خصوصی کیف پول در برنامه قرار نگیرد. برای بازیابی رمز، تحویل ایمیل را واقعاً آزمایش کنید.

۳. SALES_APPROVED و CRYPTO_ENABLED باید تا پایان بررسی تجاری خاموش بمانند. مشخصات SELLER_IDENTITY، FOOD_SAFETY_INFO، صاحب حساب، کارت و شبا، آدرس عمومی و شبکهٔ مجاز، تعداد تأییدها، قیمت، بسته‌ها، کانال‌ها و تعرفه‌ها نیازمند تأیید مسئول مربوط هستند. مسدودکننده‌های [چک‌لیست](TODO.fa.md) را قبل از راه‌اندازی ببندید.

۴. پس از مهاجرت بررسی‌شده در محیط مشابه تولید، سلامت، مجوز هر نقش، نمونهٔ خرید، سند و صف را کنترل کنید. پس از مجوز استقرار، ابتدا ترافیک محدود بفرستید و وضعیت پاسخ‌های خطا، زمان پاسخ، قفل‌های پایگاه، صف اعلان، تأیید تکراری، موجود بودن پیوست‌ها و خطاهای تسویه را پایش کنید.

۵. در صورت مشکل، سفارش جدید و worker را متوقف و رویدادهای در جریان را ثبت کنید. اگر نسخهٔ قبلی با داده‌های جدید سازگار است تصویر قبلی را با ستون‌های افزوده حفظ کنید. در غیر این صورت سرویس در تعمیرات بماند و بازیابی روی مقصد جدا با تطبیق تغییرات پس از پشتیبان انجام شود. از downgrade خودکار برای بازگرداندن منطق فروش استفاده نکنید. پرداخت، ایمیل و بازپرداخت را بدون تطبیق دوباره اجرا نکنید.
