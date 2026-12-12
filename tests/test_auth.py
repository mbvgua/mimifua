"""Authentication, session protection and password reset flows."""

from __future__ import annotations

import uuid

from src.utils.csrf_tokens import safe_next_url

DEMO_EMAIL = "demo@mimifua.co.ke"
DEMO_PASSWORD = "freshclothes"


def _signin(client, csrf_for, email: str = DEMO_EMAIL, password: str = DEMO_PASSWORD):
    token = csrf_for("/auth/login")
    return client.post(
        "/auth/login",
        data={
            "email": email,
            "password": password,
            "next": "/dashboard",
            "csrf_token": token,
        },
        follow_redirects=False,
    )


def test_dashboard_requires_signin(client) -> None:
    client.cookies.clear()
    response = client.get("/dashboard", follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/auth/login?next=/dashboard"


def test_demo_account_can_sign_in_and_out(client, csrf_for) -> None:
    client.cookies.clear()

    response = _signin(client, csrf_for)
    assert response.status_code == 303
    assert response.headers["location"] == "/dashboard"

    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert "Demo" in dashboard.text
    assert "Active orders" in dashboard.text

    token = csrf_for("/dashboard")
    signout = client.post(
        "/auth/signout", data={"csrf_token": token}, follow_redirects=False
    )
    assert signout.status_code == 303
    assert signout.headers["location"] == "/"

    protected = client.get("/dashboard", follow_redirects=False)
    assert protected.status_code == 303


def test_wrong_password_is_rejected(client, csrf_for) -> None:
    client.cookies.clear()
    response = _signin(client, csrf_for, password="wrong-password")
    assert response.status_code == 200
    assert "doesn&#39;t match" in response.text or "doesn't match" in response.text


def test_signup_creates_account_and_session(client, csrf_for) -> None:
    client.cookies.clear()
    email = f"new-{uuid.uuid4().hex[:8]}@example.com"
    token = csrf_for("/auth/register")

    response = client.post(
        "/auth/register",
        data={
            "name": "Test Person",
            "email": email,
            "phone": "+254711222333",
            "password": "supersecret1",
            "confirm_password": "supersecret1",
            "terms": "on",
            "csrf_token": token,
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/dashboard"

    dashboard = client.get("/dashboard")
    assert dashboard.status_code == 200
    assert "Test" in dashboard.text


def test_signup_rejects_duplicate_email(client, csrf_for) -> None:
    client.cookies.clear()
    token = csrf_for("/auth/register")
    response = client.post(
        "/auth/register",
        data={
            "name": "Another Person",
            "email": DEMO_EMAIL,
            "phone": "+254711222333",
            "password": "supersecret1",
            "confirm_password": "supersecret1",
            "terms": "on",
            "csrf_token": token,
        },
    )
    assert response.status_code == 200
    assert "already exists" in response.text


def test_forgot_password_always_shows_sent_state(client, csrf_for) -> None:
    client.cookies.clear()
    token = csrf_for("/auth/forgot-password")
    response = client.post(
        "/auth/forgot-password",
        data={"email": "someone@example.com", "csrf_token": token},
    )
    assert response.status_code == 200
    assert "Check your inbox." in response.text
    assert "Link sent" in response.text


def test_safe_next_url_blocks_external_redirects() -> None:
    assert safe_next_url("//evil.example.com") == "/dashboard"
    assert safe_next_url("https://evil.example.com") == "/dashboard"
    assert safe_next_url("/faqs") == "/faqs"
