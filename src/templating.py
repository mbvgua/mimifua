"""
shared jinja2 environment.

one Jinja2Templates instance is created here and imported by every controller,
which means the template directory is resolved from this module's location
rather than from the process working directory.

this module also registers the formatting filters and the flash message helper.
"""

from __future__ import annotations

from datetime import date
from typing import Any

from fastapi import Request
from fastapi.templating import Jinja2Templates

from src.config import get_settings
from src.data import CONTACT, NAV_LINKS, SERVICES, SOCIALS
from src.utils.tokens import generate_csrf_token

from src.utils.auth import get_current_user

settings = get_settings()

templates = Jinja2Templates(directory=str(settings.templates_dir))

# Register application-wide variables making them accessible to all Jinja2 templates
templates.env.globals.update(
    site_name=settings.app_name,
    nav_links=NAV_LINKS,
    socials=SOCIALS,
    contact=CONTACT,
    footer_services=SERVICES,
)


def flash(request: Request, message: str, category: str = "success") -> None:
    """
    Queue a flash message to be displayed on the next rendered page
    """

    flashes = request.session.setdefault("_flashes", [])
    flashes.append({"message": message, "category": category})
    request.session["_flashes"] = flashes


def pop_flashes(request: Request) -> list[dict[str, str]]:
    """
    Retrieve and remove queued flash messages from the session
    """

    return request.session.pop("_flashes", [])


def render(
    request: Request, template_name: str, /, *, status_code: int = 200, **context: Any
):
    """
    Render a Jinja2 template with shared application context and optional custom variables
    """

    context.setdefault("user", get_current_user(request))
    context.setdefault("flashes", pop_flashes(request))
    context.setdefault("csrf_token", generate_csrf_token(request))
    context.setdefault("current_path", request.url.path)
    context.setdefault("meta_description", settings.default_description)
    context.setdefault("current_year", date.today().year)
    return templates.TemplateResponse(
        request, template_name, context, status_code=status_code
    )
