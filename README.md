<div align="center">

# Iranian Emerald

### A complete e-commerce experience for authentic Damghan baklava — from a multilingual storefront to order, payment, and customer management

[![Nuxt](https://img.shields.io/badge/Nuxt_4-00DC82?style=for-the-badge&logo=nuxtdotjs&logoColor=white)](https://nuxt.com/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL_16-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker_Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![Playwright](https://img.shields.io/badge/Playwright-E2E-2EAD33?style=for-the-badge&logo=playwright&logoColor=white)](https://playwright.dev/)

![Damghan Baklava product showcase](frontend/public/images/product/damghan-baklava-gallery-v1.png)

</div>

## About the project

This repository contains a production-oriented full-stack e-commerce application for **Negin Sabz Iran**, focused on selling authentic Damghan baklava. It combines a responsive multilingual storefront, light and dark themes, a complete customer journey, an extensive administration panel, and a Docker-based development stack.

The project goes beyond a simple product showcase: it covers authentication, checkout, receipt uploads, order tracking, wholesale and export workflows, support tickets, notifications, content management, and operational tooling.

## Highlights

### Customer experience

- Premium product page with gallery, custom weight, packaging selection, and live pricing
- Persistent shopping cart and complete checkout flow
- Domestic bank transfers and manually reviewed international transfers. Commercial activation is gated.
- Registration, login, password recovery, and password management
- Google OAuth sign-in
- Customer account area and order history
- Public order tracking
- Support tickets and real-time notifications
- Dedicated wholesale and export request workflows
- Articles, contact, support, and purchase guide pages
- Fully responsive layouts for mobile, tablet, and desktop
- Light and dark themes
- Persian, English, Arabic, and Turkish localization

### Administration panel

- Operational dashboard and role-based access control
- User, customer, role, and permission management
- Product, category, packaging, and pricing management
- Order, payment, shipping, and receipt management
- Wholesale and export request management
- Article, page, FAQ, and homepage content management
- Ticket, notification, email, and Telegram administration
- Audit views and pricing history

### Infrastructure and quality

- Async API built with FastAPI and SQLAlchemy
- Database migrations with Alembic
- PostgreSQL for persistent data
- Redis-backed caching with an in-memory fallback
- Mailpit for local email testing
- JWT access and refresh tokens
- Argon2 password hashing
- Rate limiting and structured validation
- Backend tests with Pytest
- End-to-end tests with Playwright
- Docker health checks for every core service

## Architecture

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

## Technology stack

| Area | Technologies |
|---|---|
| Frontend | Nuxt 4, Vue 3, TypeScript, Tailwind CSS |
| UI | Nuxt Color Mode, RTL/LTR support, responsive design |
| Internationalization | Nuxt i18n — FA, EN, AR, TR |
| Backend | FastAPI, Pydantic, Uvicorn |
| Database | PostgreSQL, async SQLAlchemy, Alembic |
| Cache | Redis |
| Authentication | JWT, Argon2, Google OAuth |
| Testing | Pytest, Playwright |
| DevOps | Docker, Docker Compose, health checks |

## Sales release

See the [delivery report and operations guide](docs/DELIVERY.fa.md) and [open checklist](docs/TODO.fa.md).
Read the database section before upgrading an existing installation. Production startup does not seed the API database.
Use a dedicated sandbox for the end-to-end sales tests. No live transactions are needed.

## Quick start with Docker

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- Docker Compose v2
- Git

### 1. Clone the repository

```bash
git clone https://github.com/hadis2002/iranianEmerald.git
cd iranianEmerald
```

### 2. Create the environment file

Linux or macOS:

```bash
test -e .env || cp .env.example .env
```

PowerShell:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

> Replace `SECRET_KEY` and `JWT_SECRET` with long, randomly generated values before using the application outside local development.

### 3. Start the complete stack

```bash
docker compose up --build -d
```

### 4. Open the services

| Service | URL |
|---|---|
| Storefront | [http://localhost:3000](http://localhost:3000) |
| API documentation | [http://localhost:8000/api/docs](http://localhost:8000/api/docs) |
| Mailpit | [http://localhost:8025](http://localhost:8025) |

Check container health:

```bash
docker compose ps
```

Follow application logs:

```bash
docker compose logs -f
```

Stop the stack:

```bash
docker compose down
```

Keep the PostgreSQL data volume and back up the uploads directory before upgrading.

## Development accounts

On an empty local development database, the backend automatically creates the development users configured in `.env.example`:

| Role | Email | Password |
|---|---|---|
| Administrator | `admin@damghan.com` | `AdminPass123!` |
| Customer | `customer@damghan.com` | `CustomerPass123!` |

> These credentials are for local development only. Replace them before any public or production deployment.

## Running without Docker

### Backend

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install the dependencies, run migrations, and start the API:

```bash
pip install -r requirements.txt
# Only for an existing, verified versioned database. See docs/DELIVERY.fa.md for first use.
alembic current
alembic upgrade head
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend

```bash
cd frontend
npm ci
npm run dev
```

## Testing

### Backend test suite

```bash
cd backend
pytest
```

Run with coverage:

```bash
pytest --cov=app --cov-report=term-missing
```

### End-to-end test suite

```bash
cd frontend
npx playwright install
npm run test:e2e
```

## Environment variables

The complete configuration template and inline documentation are available in [`.env.example`](.env.example).

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | PostgreSQL or SQLite connection string |
| `REDIS_URL` | Redis connection string |
| `SECRET_KEY` | Internal application secret |
| `JWT_SECRET` | JWT signing secret |
| `FRONTEND_URL` | Public frontend origin |
| `BACKEND_URL` | Public backend origin |
| `GOOGLE_CLIENT_ID` | Google OAuth client ID |
| `GOOGLE_CLIENT_SECRET` | Google OAuth client secret |
| `EMAIL_PROVIDER` | Transactional email provider |
| `SMTP_*` | SMTP connection settings |
| `TELEGRAM_BOT_TOKEN` | Telegram bot token |
| `SALES_APPROVED` | Defaults to false. Enable only after review of commercial settings. |

Never commit a real `.env` file, production credentials, API keys, or access tokens.

## Project structure

```text
shop-project/
├── backend/
│   ├── alembic/              # Database migrations
│   ├── app/
│   │   ├── api/v1/           # API endpoints
│   │   ├── models/           # SQLAlchemy models
│   │   ├── notifications/    # Email and Telegram integrations
│   │   ├── payment/          # Payment gateway integration
│   │   ├── services/         # Business logic
│   │   └── ws/               # WebSocket infrastructure
│   └── tests/                # Backend tests
├── frontend/
│   ├── app/
│   │   ├── components/       # Vue components
│   │   ├── composables/      # Reusable application logic
│   │   ├── pages/            # Storefront and admin routes
│   │   └── assets/css/       # Application styles
│   ├── i18n/                 # Translation resources
│   ├── public/               # Fonts and image assets
│   └── tests/e2e/            # Playwright tests
├── scripts/                  # Setup and startup utilities
├── docker-compose.yml
└── .env.example
```

## Production checklist

- Set `APP_ENV=production` and configure the real HTTPS origins.
- Replace all seed and database passwords.
- Generate strong, unique application and JWT secrets.
- Inject credentials through environment variables or a secret manager.
- Configure SMTP, Resend, or Elastic Email with a verified sender.
- Back up PostgreSQL volumes and uploaded payment receipts.
- Put the application behind a reverse proxy with TLS.
- Apply suitable access restrictions and monitoring to the administration panel.
- Review CORS origins, rate limits, and payment settings before launch.

## Contributing

1. Fork the repository.
2. Create a focused feature branch.
3. Implement and test your changes.
4. Commit with a clear message.
5. Open a pull request describing the motivation and implementation.

---

<div align="center">

Built to present authentic Iranian confectionery through a modern, polished, and global shopping experience. ✦

</div>
