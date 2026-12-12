## Tech Stack

- **FastAPI** with Jinja2 templates
- **SQLite** via the Python standard library
- **Starlette sessions** and signed CSRF tokens
- **Sass modules** for styling, compiled ahead of time
- Vanilla JavaScript for the navbar, carousels, reveals, counters and FAQ tools

## Project layout

```text
src/
  config.py         environment settings
  data.py           page copy, services, plans, FAQs, images
  database.py       SQLite schema and queries
  security.py       password hashing, CSRF, safe redirects
  validators.py     shared form validation
  web.py            template rendering and flash messages
  main.py           app factory, middleware and 404 handler
  routers/          page and auth routes
templates/        Jinja2 pages and partials
static/
  scss/           modular styles
  css/            compiled stylesheet
  js/             navbar, carousel and page interactions
  favicon/        original MimiFua icons
tests/              pytest coverage
```

Images use live Unsplash URLs so they can be replaced with brand photography
without changing the layout.
