"""Public page, asset and error-handling tests."""

from __future__ import annotations

import pytest


@pytest.mark.parametrize(
    ("path", "expected"),
    [
        ("/", "Today's board"),
        ("/about-us", "Laundry people, not laundry machines."),
        ("/our-services", "Clean clothes, minus the guesswork."),
        ("/faqs", "Ask us anything."),
        ("/contact-us", "laundry sorted"),
        ("/auth/login", "Welcome back."),
        ("/auth/register", "Less laundry."),
        ("/auth/forgot-password", "Happens to the best of us"),
    ],
)
def test_public_pages_render(client, path: str, expected: str) -> None:
    response = client.get(path)
    assert response.status_code == 200
    assert expected in response.text
    assert "css/main.css" in response.text
    assert "site-footer" in response.text


def test_healthcheck(client) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_static_assets_are_served(client) -> None:
    css = client.get("/static/css/main.css")
    assert css.status_code == 200
    assert "--brand" in css.text

    script = client.get("/static/js/main.js")
    assert script.status_code == 200
    assert "data-site-header" in script.text

    carousel = client.get("/static/js/carousel.js")
    assert carousel.status_code == 200
    assert "data-carousel" in carousel.text

    favicon = client.get("/static/favicon/favicon.ico")
    assert favicon.status_code == 200

    manifest = client.get("/static/site.webmanifest")
    assert manifest.status_code == 200


def test_missing_page_uses_custom_404(client) -> None:
    response = client.get("/this-page-does-not-exist")
    assert response.status_code == 404
    assert "This page is in the spin cycle" in response.text
    assert "css/main.css" in response.text
