"""Form handling: contact messages, newsletter signup and CSRF protection."""

from __future__ import annotations

import uuid

VALID_MESSAGE = {
    "name": "Test Customer",
    "email": "customer@example.com",
    "phone": "+254700123456",
    "service": "Wash & Fold",
    "message": "Please collect 8kg from Kilimani on Friday morning.",
}


def test_contact_form_saves_message(client, csrf_for, fetch_one) -> None:
    token = csrf_for("/contact-us")
    email = f"contact-{uuid.uuid4().hex[:8]}@example.com"
    payload = {**VALID_MESSAGE, "email": email, "csrf_token": token}

    response = client.post("/contact-us", data=payload, follow_redirects=False)
    assert response.status_code == 303
    assert response.headers["location"] == "/contact-us"

    row = fetch_one(
        "SELECT guest_name, subject_category FROM messages WHERE guest_email = ?",
        (email,),
    )
    assert row is not None
    assert row["guest_name"] == "Test Customer"
    assert row["subject_category"] == "Wash & Fold"


def test_contact_form_returns_validation_errors(client, csrf_for) -> None:
    token = csrf_for("/contact-us")
    response = client.post(
        "/contact-us",
        data={
            "name": "A",
            "email": "not-an-email",
            "phone": "123",
            "service": "Not a service",
            "message": "short",
            "csrf_token": token,
        },
    )

    assert response.status_code == 200
    assert "Enter a valid email address." in response.text
    assert "Choose the service you need." in response.text
    assert "Add a little more detail" in response.text


def test_contact_form_preselects_service_from_query(client) -> None:
    response = client.get("/contact-us?service=Dry%20Cleaning")
    assert response.status_code == 200
    assert 'value="Dry Cleaning" selected' in response.text


def test_newsletter_subscribes_and_flashes(client, csrf_for, fetch_one) -> None:
    token = csrf_for("/")
    email = f"news-{uuid.uuid4().hex[:8]}@example.com"

    response = client.post(
        "/newsletter",
        data={"email": email, "next_path": "/", "csrf_token": token},
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/"

    row = fetch_one("SELECT email FROM subscribers WHERE email = ?", (email,))
    assert row is not None

    followed = client.get("/")
    assert "You&#39;re on the list" in followed.text or "You're on the list" in followed.text


def test_newsletter_rejects_invalid_email(client, csrf_for) -> None:
    token = csrf_for("/")
    response = client.post(
        "/newsletter",
        data={"email": "nope", "next_path": "/faqs", "csrf_token": token},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert (
        "That email doesn&#39;t look right" in response.text
        or "That email doesn't look right" in response.text
    )


def test_newsletter_sanitises_open_redirect(client, csrf_for) -> None:
    token = csrf_for("/")
    response = client.post(
        "/newsletter",
        data={
            "email": f"safe-{uuid.uuid4().hex[:8]}@example.com",
            "next_path": "//evil.example.com",
            "csrf_token": token,
        },
        follow_redirects=False,
    )
    assert response.status_code == 303
    assert response.headers["location"] == "/"


def test_missing_csrf_token_is_rejected(client) -> None:
    response = client.post(
        "/contact-us",
        data={**VALID_MESSAGE, "csrf_token": "forged"},
    )
    assert response.status_code == 400
    assert "form session expired" in response.json()["detail"]
