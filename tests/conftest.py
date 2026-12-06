import sys
import os
from pathlib import Path

import pytest
from dotenv import dotenv_values


# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Add project root to Python import path
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Load test environment
TEST_ENV_FILE = BASE_DIR / ".env.test"

if not TEST_ENV_FILE.is_file():
    raise RuntimeError(".env.test file not found")

test_settings = dotenv_values(TEST_ENV_FILE)

for key, value in test_settings.items():
    if value is not None:
        os.environ[key] = value
for key, value in test_settings.items():
    if value is not None:
        os.environ[key] = value

# Tests make many logins and sign-ups from one address, so switch the
# limiter off here instead of relying on what is in .env.test.
os.environ["RATE_LIMIT_ENABLED"] = "false"

for key in ("DATABASE_URL", "SECRET_KEY"):
    if not os.environ.get(key):
        raise RuntimeError(f"{key} is missing in .env.test")

# ---------------------------------
# 2. Import application dependencies
# ---------------------------------
from models.user import User
from utils.password import hash_password

from sqlalchemy.engine import make_url
from sqlalchemy.orm import Session

from fastapi.testclient import TestClient

from database.database import Base, engine, get_db




from main import app

# ---------------------------------
# 3. Protect test database
# ---------------------------------

database_url = make_url(os.environ["DATABASE_URL"])

if database_url.database != "blog_platform_test":
    raise RuntimeError(
        "Tests must use the blog_platform_test database"
    )

# ---------------------------------
# 4. Prepare test database
# ---------------------------------

@pytest.fixture(scope="session", autouse=True)
def setup_test_database():

    Base.metadata.drop_all(bind=engine)

    Base.metadata.create_all(bind=engine)

    yield

# ---------------------------------
# 5. Database session fixture
# ---------------------------------

@pytest.fixture
def db_session():

    connection = engine.connect()

    transaction = connection.begin()

    db = Session(
        bind=connection,
        autoflush=False,
        autocommit=False
    )

    def override_get_db():
        yield db

    app.dependency_overrides[get_db] = override_get_db

    yield db

    app.dependency_overrides.clear()

    db.close()

    transaction.rollback()

    connection.close()

# ---------------------------------
# 6. FastAPI TestClient fixture
# ---------------------------------

@pytest.fixture
def client(db_session):

    with TestClient(app) as test_client:

        yield test_client
@pytest.fixture
def test_user(db_session):
    user = User(
        username="loginuser",
        email="loginuser@example.com",
        password_hash=hash_password("StrongPass@123")
    )

    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)

    return user
