"""View helpers: session flashes, user context and template rendering."""

from __future__ import annotations

from datetime import date
from typing import Any

from fastapi import Request
from fastapi.templating import Jinja2Templates

from app.config import BASE_DIR, settings
from app.data import CONTACT, NAV_LINKS, SERVICES, SOCIALS
from app.security import ensure_csrf_token

TEMPLATES_DIR = BASE_DIR / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))
templates.env.globals.update(
    site_name=settings.app_name,
    nav_links=NAV_LINKS,
    socials=SOCIALS,
    contact=CONTACT,
    footer_services=SERVICES,
)


def current_user(request: Request) -> dict[str, str] | None:
    email = request.session.get("user_email")
    if not email:
        return None
    return {
        "name": request.session.get("user_name", "Friend"),
        "email": email,
    }


def flash(request: Request, message: str, category: str = "success") -> None:
    flashes = request.session.setdefault("_flashes", [])
    flashes.append({"message": message, "category": category})
    request.session["_flashes"] = flashes


def pop_flashes(request: Request) -> list[dict[str, str]]:
    return request.session.pop("_flashes", [])


def render(
    request: Request, template_name: str, /, *, status_code: int = 200, **context: Any
):
    context.setdefault("user", current_user(request))
    context.setdefault("flashes", pop_flashes(request))
    context.setdefault("csrf_token", ensure_csrf_token(request))
    context.setdefault("current_path", request.url.path)
    context.setdefault("meta_description", settings.default_description)
    context.setdefault("current_year", date.today().year)
    return templates.TemplateResponse(
        request, template_name, context, status_code=status_code
    )
