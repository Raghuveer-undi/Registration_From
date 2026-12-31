"""Runs against the PostgreSQL server in .env. Every test is rolled back."""

import pytest
from sqlalchemy import select

from app.models import Registration

VALID = {
    "full_name": "  Asha Patil ",
    "email": "Asha.Test@Example.com",
    "phone": "+91 98765-43210",
    "department": "IT",
    "password": "correct horse battery",
}


def test_saves_registration(client, session):
    response = client.post("/api/registrations", json=VALID)
    assert response.status_code == 201
    assert "password" not in response.text
    saved = session.scalar(
        select(Registration).where(Registration.email == "asha.test@example.com")
    )
    assert saved.full_name == "Asha Patil"
    assert saved.phone == "+919876543210"
    assert saved.password_hash.startswith("scrypt$")
    assert VALID["password"] not in saved.password_hash


def test_rejects_duplicate_email_in_any_case(client):
    assert client.post("/api/registrations", json=VALID).status_code == 201
    again = client.post("/api/registrations", json={**VALID, "email": "ASHA.TEST@example.com"})
    assert again.status_code == 409
    assert "email" in again.json()["errors"]


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("full_name", "   "),
        ("full_name", "Bad\u0000name"),
        ("email", "not-an-email"),
        ("phone", "12345"),
        ("department", "Unknown"),
        ("password", "12345"),
    ],
)
def test_rejects_invalid_field(client, field, value):
    response = client.post("/api/registrations", json={**VALID, field: value})
    assert response.status_code == 422
    assert list(response.json()["errors"]) == [field]


def test_validation_error_does_not_repeat_password(client):
    response = client.post("/api/registrations", json={**VALID, "password": "leaky"})
    assert "leaky" not in response.text


def test_accepts_six_character_password(client):
    response = client.post("/api/registrations", json={**VALID, "password": "123456"})
    assert response.status_code == 201
