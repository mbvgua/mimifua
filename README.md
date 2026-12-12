# MimiFua

MimiFua is a laundry and dry-cleaning studio in Nairobi, Kenya. This repository contains
the full server-rendered site: marketing pages, service menus, FAQs, contact and
newsletter forms, account sign-in/sign-up, and a protected customer dashboard.

## Getting started

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
make seed   # optional: create the demo accounts
make dev
```

Open <http://127.0.0.1:8000>.

The demo customer is:

```text
demo@mimifua.co.ke
freshclothes
```

## Styles

Styles are split into `abstracts`, `base`, `components` and `pages`. Compile them
with the globally installed Sass binary whenever you edit a `.scss` file:

```bash
sass src/static/scss/main.scss src/static/css/main.css --no-source-map
```

Use `--style=compressed` for a production build. The compiled stylesheet is
served from `src/static/css/main.css`, so no Node process is needed at runtime.

## Tests

```bash
make test
```

Tests use a temporary SQLite database and cover page rendering, forms, CSRF
checks and the authentication flows.

## Docker

```bash
docker build -t mimifua .
docker run --rm -p 8000:8000 -e SECRET_KEY="$(openssl rand -hex 32)" mimifua
```

Or with Compose:

```bash
docker compose up --build
```

Set `SECURE_HTTPS_COOKIES_ONLY=true` when serving over HTTPS. The Compose setup
keeps the SQLite database in a named volume.
