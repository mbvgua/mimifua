"""
Shared Jinja2 environment and rendering helpers.

A single ``Jinja2Templates`` instance is used by every controller, so the
template directory resolves from this module rather than the process working
directory.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from fastapi import Request
from fastapi.templating import Jinja2Templates

from src.config import get_settings
from src.data import CONTACT, NAV_LINKS, SERVICES, SOCIALS
from src.utils.csrf_tokens import generate_csrf_token

settings = get_settings()

templates = Jinja2Templates(directory=str(settings.templates_dir))

templates.env.globals.update(
    site_name=settings.app_name,
    nav_links=NAV_LINKS,
    socials=SOCIALS,
    contact=CONTACT,
    footer_services=SERVICES,
)


def flash(request: Request, message: str, category: str = "success") -> None:
    """Queue a flash message for the next rendered page."""

    flashes = request.session.setdefault("_flashes", [])
    flashes.append({"message": message, "category": category})
    request.session["_flashes"] = flashes


def pop_flashes(request: Request) -> list[dict[str, str]]:
    """Return and clear queued flash messages."""

    return request.session.pop("_flashes", [])


def render(
    request: Request,
    template_name: str,
    /,
    *,
    status_code: int = 200,
    **context: Any,
):
    """Render a template with the shared site context."""

    context.setdefault("user", None)
    context.setdefault("flashes", pop_flashes(request))
    context.setdefault("csrf_token", generate_csrf_token(request))
    context.setdefault("current_path", request.url.path)
    context.setdefault("meta_description", settings.default_description)
    context.setdefault("current_year", date.today().year)

    return templates.TemplateResponse(
        request, template_name, context, status_code=status_code
    )
