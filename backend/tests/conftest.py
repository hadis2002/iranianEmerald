# ruff: noqa: E402
# Configure the disposable environment before importing the application.
import os
import tempfile
from pathlib import Path

# Keep the throwaway test database portable: a literal /tmp does not exist on
# every supported developer platform.
TEST_DB_PATH = Path(tempfile.gettempdir()) / "iranian-emerald-test.db"

os.environ["APP_ENV"] = "test"
os.environ["APP_DEBUG"] = "false"
os.environ["DATABASE_URL"] = f"sqlite+aiosqlite:///{TEST_DB_PATH.as_posix()}"
os.environ["REDIS_URL"] = "memory://"
os.environ["JWT_SECRET"] = "test-jwt-secret-value-for-unit-tests"
os.environ["SECRET_KEY"] = "test-secret-key-value"
os.environ["ZIBAL_MOCK"] = "true"
os.environ["ZIBAL_MERCHANT"] = "zibal"
os.environ["TELEGRAM_ENABLED"] = "false"
os.environ["RATE_LIMIT_PER_MINUTE"] = "10000"
os.environ["AUTH_RATE_LIMIT_PER_MINUTE"] = "10000"
os.environ["FRONTEND_URL"] = "http://localhost:3000"
os.environ["EMAIL_ENABLED"] = "false"
os.environ["EMAIL_PROVIDER"] = "elasticemail"
os.environ["ELASTIC_EMAIL_API_KEY"] = ""
os.environ["ELASTIC_EMAIL_SENDER_EMAIL"] = ""
os.environ["ELASTIC_EMAIL_SENDER_NAME"] = ""
os.environ["SMTP_HOST"] = ""
os.environ["SMTP_PORT"] = "587"
os.environ["SMTP_USER"] = ""
os.environ["SMTP_PASSWORD"] = ""
os.environ["SMTP_TLS"] = "true"
os.environ["RESEND_API_KEY"] = ""

if TEST_DB_PATH.exists():
    TEST_DB_PATH.unlink()

import pytest
from httpx import ASGITransport, AsyncClient

from app.config import get_settings

get_settings.cache_clear()

from app.database import SessionLocal, init_db
from app.main import app
from app.seed import seed_if_empty


@pytest.fixture
async def client():
    await init_db()
    async with SessionLocal() as session:
        await seed_if_empty(session)
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


async def auth_header(client: AsyncClient, email: str, password: str) -> dict[str, str]:
    response = await client.post("/api/v1/auth/login", json={"email": email, "password": password})
    assert response.status_code == 200, response.text
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
