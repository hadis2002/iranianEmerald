<div dir="rtl" align="right">

# فروشگاه نگین سبز ایران

### تجربه‌ای کامل برای فروش آنلاین باقلوای دامغانی؛ از ویترین چندزبانه تا مدیریت سفارش، پرداخت و مشتریان

[![Nuxt](https://img.shields.io/badge/Nuxt_4-00DC82?style=for-the-badge&logo=nuxtdotjs&logoColor=white)](https://nuxt.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL_16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![Playwright](https://img.shields.io/badge/Playwright-E2E-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev/)

![نمای محصول باقلوای دامغانی](frontend/public/images/product/damghan-baklava-gallery-v1.png)

## درباره پروژه

این پروژه یک فروشگاه Full-stack برای برند «نگین سبز ایران» است که با تمرکز بر فروش باقلوای دامغانی طراحی شده. رابط کاربری واکنش‌گرا، پشتیبانی از حالت روشن و تاریک، تجربه چندزبانه، پنل مدیریت جامع و زیرساخت Docker، پروژه را از یک ویترین ساده به یک سامانه فروش واقعی تبدیل می‌کند.

## امکانات کلیدی

### تجربه مشتری

- صفحه محصول حرفه‌ای با گالری، وزن دلخواه، انتخاب بسته‌بندی و محاسبه قیمت
- سبد خرید پایدار و فرایند کامل ثبت سفارش
- پرداخت آزمایشی و پرداخت کارت‌به‌کارت همراه با بارگذاری رسید
- ثبت‌نام، ورود، بازیابی و تغییر رمز عبور
- ورود با حساب Google
- حساب کاربری، تاریخچه سفارش‌ها و رهگیری سفارش
- سیستم تیکت و اعلان‌های بلادرنگ
- سفارش عمده و درخواست صادرات با گردش‌کار اختصاصی
- صفحات محتوا، مقالات، تماس، پشتیبانی و راهنمای خرید
- طراحی کاملاً Responsive برای موبایل، تبلت و دسکتاپ
- حالت روشن و تاریک
- پشتیبانی از فارسی، انگلیسی، عربی و ترکی

### پنل مدیریت

- داشبورد مدیریتی و کنترل دسترسی مبتنی بر نقش
- مدیریت کاربران، مشتریان، نقش‌ها و مجوزها
- مدیریت محصولات، دسته‌بندی‌ها، بسته‌بندی و قیمت‌گذاری
- مدیریت سفارش‌ها، پرداخت‌ها، ارسال و رسیدها
- مدیریت درخواست‌های عمده و صادرات
- مدیریت مقالات، صفحات، FAQ و محتوای صفحه اصلی
- مدیریت تیکت‌ها، اعلان‌ها، ایمیل و Telegram
- گزارش رویدادها و تاریخچه تغییر قیمت

### زیرساخت و کیفیت

- API ناهمگام با FastAPI و SQLAlchemy
- مهاجرت دیتابیس با Alembic
- PostgreSQL برای داده‌های اصلی و Redis برای cache
- Mailpit برای آزمایش ایمیل در محیط توسعه
- احراز هویت JWT با access و refresh token
- هش امن رمز عبور با Argon2
- Rate limiting و اعتبارسنجی ورودی‌ها
- تست‌های Backend با Pytest
- تست‌های End-to-End با Playwright
- Healthcheck برای سرویس‌های Docker

## معماری

```text
Browser
   │
   ▼
Nuxt 4 Frontend :3000
   │ REST / WebSocket
   ▼
FastAPI Backend :8000
   ├── PostgreSQL :5432
   ├── Redis      :6379
   └── Mailpit    :1025 / UI :8025
```

## فناوری‌ها

| بخش | فناوری |
|---|---|
| Frontend | Nuxt 4, Vue 3, TypeScript, Tailwind CSS |
| UI | Nuxt Color Mode, RTL/LTR, Responsive Design |
| Internationalization | Nuxt i18n — FA, EN, AR, TR |
| Backend | FastAPI, Pydantic, Uvicorn |
| Database | PostgreSQL, SQLAlchemy Async, Alembic |
| Cache | Redis |
| Authentication | JWT, Argon2, Google OAuth |
| Testing | Pytest, Playwright |
| DevOps | Docker, Docker Compose, Healthchecks |

## اجرای سریع با Docker

### پیش‌نیازها

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Docker Compose v2
- Git

### ۱. دریافت پروژه

```bash
git clone https://github.com/hadis2002/shop-project.git
cd shop-project
```

### ۲. ساخت فایل تنظیمات

در Linux یا macOS:

```bash
cp .env.example .env
```

در PowerShell:

```powershell
Copy-Item .env.example .env
```

> مقادیر `SECRET_KEY` و `JWT_SECRET` را برای محیط واقعی حتماً با رشته‌های تصادفی و امن جایگزین کنید.

### ۳. اجرای تمام سرویس‌ها

```bash
docker compose up --build -d
```

### ۴. دسترسی به سرویس‌ها

| سرویس | آدرس |
|---|---|
| فروشگاه | [http://localhost:3000](http://localhost:3000) |
| مستندات API | [http://localhost:8000/api/docs](http://localhost:8000/api/docs) |
| Mailpit | [http://localhost:8025](http://localhost:8025) |

بررسی وضعیت کانتینرها:

```bash
docker compose ps
```

مشاهده لاگ‌ها:

```bash
docker compose logs -f
```

توقف پروژه:

```bash
docker compose down
```

توقف و پاک‌کردن volumeهای توسعه:

```bash
docker compose down -v
```

## حساب‌های توسعه

پس از seed شدن دیتابیس، حساب‌های پیش‌فرض موجود در `.env.example` قابل استفاده‌اند:

| نقش | ایمیل | رمز عبور |
|---|---|---|
| مدیر | `admin@damghan.com` | `AdminPass123!` |
| مشتری | `customer@damghan.com` | `CustomerPass123!` |

> این اطلاعات فقط برای محیط توسعه است. پیش از هرگونه انتشار عمومی، رمزها را تغییر دهید.

## اجرای بدون Docker

### Backend

```bash
cd backend
python -m venv .venv
```

فعال‌سازی محیط مجازی در PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

سپس:

```bash
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
npm ci
npm run dev
```

## تست‌ها

### تست Backend

```bash
cd backend
pytest
```

همراه با coverage:

```bash
pytest --cov=app --cov-report=term-missing
```

### تست End-to-End

```bash
cd frontend
npx playwright install
npm run test:e2e
```

## متغیرهای محیطی مهم

تمام گزینه‌ها همراه با توضیح در فایل [`.env.example`](.env.example) قرار دارند.

| متغیر | کاربرد |
|---|---|
| `DATABASE_URL` | اتصال PostgreSQL یا SQLite |
| `REDIS_URL` | اتصال Redis |
| `SECRET_KEY` | کلید داخلی برنامه |
| `JWT_SECRET` | امضای توکن‌های JWT |
| `FRONTEND_URL` | آدرس عمومی Frontend |
| `BACKEND_URL` | آدرس عمومی Backend |
| `GOOGLE_CLIENT_ID` | شناسه Google OAuth |
| `GOOGLE_CLIENT_SECRET` | کلید محرمانه Google OAuth |
| `EMAIL_PROVIDER` | سرویس ارسال ایمیل |
| `SMTP_*` | تنظیمات SMTP |
| `TELEGRAM_BOT_TOKEN` | توکن ربات Telegram |
| `ZIBAL_MERCHANT` | شناسه درگاه Zibal |

هیچ فایل `.env` واقعی یا کلید محرمانه‌ای را commit نکنید.

## ساختار پروژه

```text
shop-project/
├── backend/
│   ├── alembic/              # مهاجرت‌های دیتابیس
│   ├── app/
│   │   ├── api/v1/           # Endpointهای API
│   │   ├── models/           # مدل‌های SQLAlchemy
│   │   ├── notifications/    # Email و Telegram
│   │   ├── payment/          # درگاه پرداخت
│   │   ├── services/         # منطق کسب‌وکار
│   │   └── ws/               # WebSocket
│   └── tests/                # تست‌های Backend
├── frontend/
│   ├── app/
│   │   ├── components/       # کامپوننت‌های Vue
│   │   ├── composables/      # منطق قابل استفاده مجدد
│   │   ├── pages/            # صفحات فروشگاه و مدیریت
│   │   └── assets/css/       # استایل‌ها
│   ├── i18n/                 # ترجمه‌ها
│   ├── public/               # فونت‌ها و تصاویر
│   └── tests/e2e/            # تست‌های Playwright
├── scripts/                  # اسکریپت‌های راه‌اندازی
├── docker-compose.yml
└── .env.example
```

## نکات Production

- `APP_ENV=production` و URLهای واقعی HTTPS را تنظیم کنید.
- رمزهای پیش‌فرض seed را تغییر دهید.
- برای PostgreSQL رمز قوی تعریف کنید.
- کلیدهای محرمانه را فقط از Secret Manager یا متغیر محیطی تزریق کنید.
- SMTP، Resend یا Elastic Email را با sender تأییدشده پیکربندی کنید.
- volumeهای PostgreSQL و فایل‌های رسید را backup بگیرید.
- reverse proxy، TLS و محدودیت دسترسی مناسب برای پنل مدیریت در نظر بگیرید.

## مشارکت

1. پروژه را Fork کنید.
2. یک branch برای تغییر خود بسازید.
3. تغییرات را همراه با تست مناسب commit کنید.
4. Pull Request باز کنید و توضیح روشنی از تغییر ارائه دهید.

---

<div align="center">

ساخته‌شده برای ارائه شیرینی اصیل ایرانی با تجربه‌ای مدرن و جهانی ✦

</div>

</div>
