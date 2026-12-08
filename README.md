# BlogHub

A multi-user blogging web app. People can register, write posts, edit and delete their own posts, and share them. An **admin role** can moderate posts and manage users.

Built end to end with a **FastAPI** REST backend, a **PostgreSQL** database managed with **SQLAlchemy 2.0** and **Alembic** migrations, and a responsive front end written in **plain HTML, CSS and JavaScript** (no framework).

---

## Table of contents

- [Features](#features)
- [Tech stack](#tech-stack)
- [Project structure](#project-structure)
- [Getting started](#getting-started)
- [Configuration](#configuration)
- [Making yourself an admin](#making-yourself-an-admin)
- [API reference](#api-reference)
- [Pages](#pages)
- [Data model](#data-model)
- [Validation rules](#validation-rules)
- [Security and reliability](#security-and-reliability)
- [Running the tests](#running-the-tests)
- [Continuous integration](#continuous-integration)
- [Database migrations](#database-migrations)
- [Deploying](#deploying)
- [Known limitations](#known-limitations)
- [Roadmap](#roadmap)
- [Author](#author)

---

## Features

**Readers and writers**
- Register and log in with a username and password. Login ignores capitalization, so `Anita` and `anita` are the same account.
- Create, edit and delete your own posts.
- The home page shows a card with a short preview for every post, newest first. Posts load 10 at a time with a **Load more** button.
- Every post has its own page.
- **Drafts are not lost.** A new post is saved in your browser while you type. If your login expires while you write or edit, the text is kept and restored after you log in again, and you are sent back to where you were.
- Profile page showing your account details (id, username, email, join date).
- Share a post by copying the link, or through WhatsApp or email.
- Dark mode, remembered between visits, and a layout that adapts to tablets and phones.
- A friendly 404 page for wrong web addresses and for posts that don't exist.

**Access control**
- Only the **author** can edit a post. Only the **author or an admin** can delete it.
- Edit and Delete buttons appear only for people allowed to use them, and the **server enforces the same rules**. Hiding a button is never the only protection.
- Usernames and emails are unique **regardless of capitalization**, so `Admin` and `admin` cannot both exist.

**Admin panel** (`/admin`)
- Lists all registered users.
- Deletes regular users together with all of their posts.
- Admin accounts are protected: they cannot be deleted from the panel, and an admin cannot delete their own account.
- Admin status cannot be obtained through the sign-up form. It is granted directly in the database.

---

## Tech stack

| Layer | Technology | Role |
|---|---|---|
| Language | Python 3.13 | Backend |
| Web framework | FastAPI | REST API, dependency injection, interactive docs at `/docs` |
| Validation | Pydantic v2 | Checks every request and shapes every response |
| Database | PostgreSQL + psycopg 3 | Stores users and posts |
| ORM | SQLAlchemy 2.0 (typed `Mapped` models) | Tables as Python classes, one-to-many relationship, cascade delete |
| Migrations | Alembic | Builds the schema from an empty database and versions every change |
| Authentication | JWT (python-jose) | Signed login tokens that expire (30 minutes by default) |
| Password hashing | Argon2id (pwdlib) | Only salted hashes are stored |
| Rate limiting | slowapi | Limits repeated logins, sign-ups and new posts per IP address |
| Templates | Jinja2 | Serves the HTML pages |
| Front end | Vanilla JavaScript, CSS | `fetch` with `async/await`, DOM updates, `localStorage`, responsive CSS |
| Config | python-dotenv | Secrets and the database URL stay out of the code |
| Tests | pytest + FastAPI TestClient | 61 tests against a separate database |
| CI | GitHub Actions | Builds the schema from migrations, checks they match the models, runs the tests |

---

## Project structure

```
BlogHub/
├── main.py                 # FastAPI app: HTML page routes + REST API + error handlers
├── schemas.py              # Pydantic request / response models and validation
├── models/
│   ├── user.py             # User table (is_admin flag, posts relationship)
│   └── post.py             # Post table (author foreign key, created_at, updated_at)
├── utils/
│   ├── auth.py             # JWT creation, get_current_user, get_current_admin
│   └── password.py         # Argon2id hashing and verification
├── database/
│   └── database.py         # Engine, session, get_db dependency
├── alembic/                # Migration environment and 7 revisions
├── templates/              # Jinja2 pages: index, login, register, profile,
│                           #   blog, new_post, edit_post, admin, 404
├── static/
│   ├── css/style.css       # Styling, dark mode, responsive breakpoints
│   └── js/app.js           # Front-end logic (auth, posts, drafts, admin)
├── tests/                  # pytest suite (auth, JWT, posts, admin, passwords)
├── .github/workflows/ci.yml  # GitHub Actions: migrations check + tests
├── alembic.ini
├── .env.example            # Template for the required settings
├── pyproject.toml          # Project metadata and dependencies (uv)
└── requirements.txt        # Pinned dependencies (pip)
```

---

## Getting started

**You need:** Python 3.13 and PostgreSQL.

**1. Get the code**

```bash
git clone https://github.com/santhoshakula1/BlogHub.git
cd BlogHub
python -m venv .venv
```

Activate the virtual environment:

- Windows PowerShell: `.venv\Scripts\Activate.ps1`
- macOS / Linux: `source .venv/bin/activate`

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

Prefer [uv](https://docs.astral.sh/uv/)? Run `uv sync` instead. It also installs the test tools (pytest and pytest-cov).

**3. Create an empty database** (with `psql` or pgAdmin)

```sql
CREATE DATABASE blog_platform;
```

**4. Configure settings**

Copy `.env.example` to `.env` (Windows PowerShell: `Copy-Item .env.example .env`) and fill in your values. See [Configuration](#configuration).

Generate a strong secret key. The app refuses to start with a short or example one:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**5. Create the tables**

```bash
alembic upgrade head
```

**6. Start the app**

```bash
uvicorn main:app --reload
```

Open **http://127.0.0.1:8000**, register an account and create a post. Interactive API docs are at **http://127.0.0.1:8000/docs**.

---

## Configuration

Settings are read from a `.env` file in the project root, or from real environment variables. `.env` is ignored by Git. Never commit it.

| Variable | Required | Default | Meaning |
|---|---|---|---|
| `DATABASE_URL` | yes | none | PostgreSQL connection string. `postgres://` and `postgresql://` are converted to `postgresql+psycopg://` automatically. |
| `SECRET_KEY` | yes | none | Signs login tokens. Must be at least 32 characters and not an example value, or the app refuses to start. |
| `ALGORITHM` | no | `HS256` | Token signing algorithm. Must be `HS256`, `HS384` or `HS512`. |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | no | `30` | How long a login token stays valid. |
| `RATE_LIMIT_ENABLED` | no | `true` | Set to `false` to turn rate limiting off (useful for tests). |

Example `.env`:

```env
DATABASE_URL="postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/blog_platform"
SECRET_KEY=paste-the-generated-64-character-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

---

## Making yourself an admin

Register an account first, then run this in `psql` or pgAdmin with your own username:

```sql
UPDATE users SET is_admin = true WHERE username = 'your_username';
```

Log in again (or refresh). An **Admin** link appears in the navbar.

---

## API reference

Interactive documentation is available at `/docs` while the app is running. Protected endpoints expect the header:

```
Authorization: Bearer <token>
```

| Method | Endpoint | Who can use it | Notes |
|---|---|---|---|
| `POST` | `/api/auth/register` | Anyone | 10 per hour per IP. `400` if username or email already exists. |
| `POST` | `/api/auth/login` | Anyone | 5 per minute per IP. Returns `access_token` and `token_type`. `401` for wrong details. |
| `GET` | `/api/auth/me` | Logged-in user | Returns `id`, `username`, `email`, `created_at`, `is_admin`. |
| `GET` | `/api/posts?limit=10&offset=0` | Anyone | A page of posts with short previews. `limit` is 1 to 50. |
| `GET` | `/api/posts/{id}` | Anyone | The full post, including `updated_at` (empty until first edited). `404` if missing. |
| `POST` | `/api/posts` | Logged-in user | 30 per hour per IP. |
| `PUT` | `/api/posts/{id}` | Post author | Sets `updated_at`. `403` for anyone else. |
| `DELETE` | `/api/posts/{id}` | Post author or admin | `403` for anyone else. |
| `GET` | `/api/admin/users` | Admin | Lists all users. |
| `DELETE` | `/api/admin/users/{id}` | Admin | Regular users only. Their posts are deleted too. |

**Status codes used:** `200`, `400`, `401`, `403`, `404`, `422` (validation), `429` (rate limit, with a `Retry-After` header), `500`.

**Example**

```bash
# log in
curl -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "anita", "password": "a-strong-password"}'

# create a post with the returned token
curl -X POST http://127.0.0.1:8000/api/posts \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title": "Hello", "content": "My first post"}'
```

---

## Pages

| Page | Purpose |
|---|---|
| `/` | Home: list of posts with Load more |
| `/login` | Log in |
| `/register` | Create an account |
| `/profile` | Your account details |
| `/new-post` | Write a post (draft saved while you type) |
| `/blog/{id}` | Read one post, share it, edit or delete it if allowed |
| `/edit-post/{id}` | Edit your post |
| `/admin` | Admin panel: list and delete users |

Page routes only serve the HTML shell. The page then loads its data from the API with JavaScript.
Opening `/blog/{id}` or `/edit-post/{id}` for a post that doesn't exist shows the 404 page.

---

## Data model

**users**

| Column | Type | Notes |
|---|---|---|
| `id` | integer | Primary key |
| `username` | string(50) | Unique, indexed, also unique ignoring case |
| `email` | string(100) | Unique, indexed, also unique ignoring case |
| `password_hash` | string(255) | Argon2id hash |
| `created_at` | timestamp with time zone | Set when the account is created |
| `bio` | text, optional | Column exists but is not used by the app yet |
| `is_admin` | boolean | Defaults to `false` |

**posts**

| Column | Type | Notes |
|---|---|---|
| `id` | integer | Primary key |
| `title` | string(100) | Required |
| `content` | text | Required |
| `author_id` | integer | Foreign key to `users.id` |
| `created_at` | timestamp with time zone | Set by the database (`now()`) |
| `updated_at` | timestamp with time zone, optional | Empty until the post is first edited |

One user has many posts. Deleting a user deletes all of their posts.
`author_id` and `created_at` are indexed, because the home page sorts by date and looks posts up by author.
---

## Validation rules

| Field | Rules |
|---|---|
| Username | 3 to 30 characters: letters, numbers and underscores only. Spaces around it are trimmed. |
| Email | Must be a valid email address, at most 100 characters. Stored in lowercase. |
| Password | 8 to 128 characters. Cannot be only spaces. Very common passwords (like `password123`) are refused. |
| Post title | 1 to 100 characters after trimming spaces. |
| Post content | 1 to 20,000 characters after trimming spaces. |

---

## Security and reliability

| Protection | How it works |
|---|---|
| **Input validation** | Pydantic checks every request body and query value. |
| **Rate limiting** | Per IP address: login 5 per minute, registration 10 per hour, new posts 30 per hour. Too many attempts get a clear "please wait" message and a `Retry-After` header. |
| **Strong secrets enforced** | The app will not start if `SECRET_KEY` is missing, shorter than 32 characters or an example value, or if `ALGORITHM` is not a supported HMAC type. |
| **Password storage** | Argon2id salted hashes only. Plain passwords are never stored or logged. |
| **Same message for bad login** | A wrong username and a wrong password both return "Invalid username or password" and take about the same time, so usernames can't be guessed from response speed. |
| **Security headers** | `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy` and `Permissions-Policy` on every response. `Strict-Transport-Security` is added over HTTPS. |
| **Safe errors and logs** | Server problems are logged with Python `logging`. Database values are hidden from error messages. A failed save, edit or delete is rolled back, logged, and answered with a clean 500. |
| **XSS-safe pages** | Text from users is inserted into pages as plain text, never as HTML. |
| **Resilient database connection** | `pool_pre_ping` re-checks a connection before use, so a restarted database does not cause errors. |
| **Privilege escalation blocked** | The sign-up form cannot set `is_admin`. |

---

## Running the tests

The tests use a **separate** database because they delete and recreate every table.

**1. Create the test database.** It must be named exactly `blog_platform_test`.

```sql
CREATE DATABASE blog_platform_test;
```

**2. Create a file named `.env.test`** in the project root (Git ignores it):

```env
DATABASE_URL="postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/blog_platform_test"
SECRET_KEY=any-random-test-only-string-at-least-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```


**3. Run pytest**

```bash
pytest
```

The tests refuse to start if `.env.test` is missing or if the database is not named `blog_platform_test`, so your real data cannot be wiped by accident. Each test runs inside a transaction that is rolled back afterwards.

**What is covered**

| File | Covers |
|---|---|
| `test_auth.py` | Registration, duplicates (including different capitalization), invalid data, sign-up cannot set `is_admin` |
| `test_login.py` | Login success and failure, token contents, login rate limit |
| `test_jwt.py` | `/api/auth/me` with valid, missing, invalid and malformed tokens |
| `test_password.py` | Hashing and verification |
| `test_posts.py` | Create, list, paginate, read, update and delete (including `updated_at`), permission checks, 404 for missing post pages |
| `test_admin.py`, `test_admin_delete.py` | Admin-only access, deleting users, protected admins |
| `test_setup.py` | The home page loads, security headers are present |

For a coverage report: `pytest --cov`.

## Continuous integration

Every push to `main` and every pull request runs a GitHub Actions workflow (`.github/workflows/ci.yml`) that:

1. Starts a temporary PostgreSQL 16 database.
2. Builds the schema from an empty database using only the Alembic migrations, then runs `alembic check` to confirm the models and migrations agree.
3. Runs the full `pytest` suite against a separate test database.

A red cross on a commit means a test or a migration failed. Open the **Actions** tab on GitHub to see which step.

---

## Database migrations

Alembic builds the entire schema from an empty database and tracks every later change. After editing a model:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

To undo the latest migration: `alembic downgrade -1`.

Read the generated file before applying it. Autogenerate can miss things.
Run `alembic check` to confirm every model change has a migration. CI runs it too.
---

## Deploying

The steps above are for development. On a server:

- Use a **new** random `SECRET_KEY` (never the one from your laptop) and a hosted PostgreSQL database, set as environment variables on the host.
- Run `alembic upgrade head` once against that database.
- Start without `--reload`. Behind a proxy or hosting platform that provides HTTPS, use:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips="*"
```

The proxy flags make rate limits count each visitor's real IP address instead of the proxy's.

---

## Known limitations

- **Login token in `localStorage`.** It is readable by any script running on the page. An httpOnly cookie plus a Content-Security-Policy header would be safer.
- **Rate limits are kept in memory.** They reset when the app restarts and are not shared between several running copies.
- **`bio` is not used yet.** The column exists, but no endpoint or page reads or writes it.
- **Posts are plain text.** There is no Markdown or image support.
- **No password reset, email verification or token refresh.** A login lasts until the token expires.
- **Front-end code is in one file** (`static/js/app.js`).

---

## Roadmap

- [x] Pagination on the home page
- [x] Proper email format validation
- [x] Rate limiting and security headers
- [x] Admin panel
- [x] Automated tests with pytest (61 tests)
- [x] CI workflow (GitHub Actions: migrations check and pytest on every push)
- [ ] Author pages and an edit-profile page (using `bio`)
- [ ] Comments, likes and post categories
- [ ] Search
- [ ] Docker setup and a live deployment

---

## Author

**Santhosh** · [GitHub: @santhoshakula1](https://github.com/santhoshakula1)