from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import update

from app import mailer
from app.models import LoginSession, PasswordReset

EMAIL, PASSWORD = "login.test@example.com", "first-pass"


@pytest.fixture
def links(monkeypatch):
    sent = []
    monkeypatch.setattr(mailer, "send_reset_link", lambda email, link: sent.append((email, link)))
    return sent


@pytest.fixture
def account(client):
    details = {"full_name": "Login Test", "phone": "9876543210", "department": "IT"}
    response = client.post(
        "/api/registrations", json={**details, "email": EMAIL, "password": PASSWORD}
    )
    assert response.status_code == 201


def login(client, password=PASSWORD, email=EMAIL):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def request_token(client, links):
    assert client.post("/api/auth/forgot-password", json={"email": EMAIL}).status_code == 200
    return links[-1][1].split("#token=")[1]


def reset(client, token, password="second-pass"):
    return client.post("/api/auth/reset-password", json={"token": token, "password": password})


def test_login_and_logout(client, account):
    assert client.get("/api/auth/me").status_code == 401
    response = login(client, email=EMAIL.upper())
    assert response.status_code == 200
    assert "httponly" in response.headers["set-cookie"].lower()
    assert "password" not in response.text
    assert client.get("/api/auth/me").json()["email"] == EMAIL
    token = client.cookies["registration_session"]
    assert client.post("/api/auth/logout").status_code == 204
    client.cookies.set("registration_session", token)
    assert client.get("/api/auth/me").status_code == 401


def test_wrong_password_and_unknown_email_look_the_same(client, account):
    wrong, unknown = login(client, "wrong-pass"), login(client, email="nobody@example.com")
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_password_guessing_is_limited(client, account):
    for _ in range(10):
        assert login(client, "wrong-pass").status_code == 401
    assert login(client).status_code == 429


def test_expired_session_is_rejected(client, session, account):
    login(client)
    session.execute(update(LoginSession).values(expires_at=datetime.now(UTC) - timedelta(minutes=1)))
    assert client.get("/api/auth/me").status_code == 401


def test_reset_changes_password_once_and_signs_out(client, account, links):
    login(client)
    token = request_token(client, links)
    assert links[0][0] == EMAIL
    assert reset(client, token).status_code == 200
    assert client.get("/api/auth/me").status_code == 401
    assert login(client).status_code == 401
    assert login(client, "second-pass").status_code == 200
    assert reset(client, token, "third-pass").status_code == 400


def test_rejected_new_password_does_not_use_up_the_link(client, account, links):
    token = request_token(client, links)
    assert reset(client, token, "12345").status_code == 422
    assert reset(client, token).status_code == 200


def test_expired_reset_link_is_rejected(client, session, account, links):
    token = request_token(client, links)
    session.execute(update(PasswordReset).values(expires_at=datetime.now(UTC) - timedelta(minutes=1)))
    assert reset(client, token).status_code == 400


def test_forgot_password_does_not_reveal_accounts_or_flood(client, account, links):
    known = client.post("/api/auth/forgot-password", json={"email": EMAIL})
    unknown = client.post("/api/auth/forgot-password", json={"email": "nobody@example.com"})
    assert known.status_code == unknown.status_code == 200
    assert known.json() == unknown.json()
    client.post("/api/auth/forgot-password", json={"email": EMAIL})
    assert len(links) == 1
