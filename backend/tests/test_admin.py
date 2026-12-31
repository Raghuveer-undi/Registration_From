import pytest
from sqlalchemy import select

from app import mailer
from app.accounts import move
from app.models import PasswordReset, Registration

URL = "/api/admin/registrations"
PERSON = {
    "full_name": "Zubin Qtest",
    "email": "zubin.qtest@example.com",
    "phone": "9876543210",
    "department": "HR",
}


def register(client, **changes):
    response = client.post(
        "/api/registrations", json={**PERSON, "password": "first-pass", **changes}
    )
    assert response.status_code == 201
    return response.json()["id"]


def login(client, email):
    body = {"email": email, "password": "first-pass"}
    assert client.post("/api/auth/login", json=body).status_code == 200


@pytest.fixture
def person(client):
    return register(client)


@pytest.fixture
def admin(client, admins, users, person):
    email = "admin.qtest@example.com"
    number = register(client, email=email, full_name="Admin Qtest")
    move(users.get(Registration, number), admins, is_admin=True)
    login(client, email)
    return email


def test_only_admins_have_access(client, person):
    calls = [("GET", URL), ("GET", f"{URL}/{person}"), ("PUT", f"{URL}/{person}")]
    for method, url in calls:
        assert client.request(method, url, json=PERSON).status_code == 401
    login(client, PERSON["email"])
    for method, url in calls:
        assert client.request(method, url, json=PERSON).status_code == 403


def test_nobody_can_register_as_admin(client, users):
    register(client, is_admin=True)
    user = users.scalar(select(Registration).where(Registration.email == PERSON["email"]))
    assert user.is_admin is False


def test_list_search_and_view(client, admin, person):
    assert client.get(URL).json()["total"] >= 1
    super_admins = client.get(URL, params={"role": "admin", "search": "qtest"}).json()["items"]
    assert [item["email"] for item in super_admins] == [admin]
    found = client.get(URL, params={"search": "ZUBIN.q"}).json()
    assert [item["id"] for item in found["items"]] == [person]
    assert "password" not in str(found)
    # Wildcard characters are searched for literally.
    assert client.get(URL, params={"search": "zubin%qtest"}).json()["total"] == 0
    assert client.get(URL, params={"search": "\0"}).status_code == 200
    assert client.get(f"{URL}/{person}").json()["full_name"] == PERSON["full_name"]
    assert client.get(f"{URL}/2147483647").status_code == 404


def test_pages(client, users, admin):
    users.add_all(
        Registration(**{**PERSON, "email": f"page{n}@example.com", "full_name": "Pagetest"}, password_hash="x")
        for n in range(25)
    )
    users.flush()
    pages = [client.get(URL, params={"search": "Pagetest", "page": n}).json() for n in (1, 2)]
    assert [len(page["items"]) for page in pages] == [20, 5]
    assert len({item["id"] for page in pages for item in page["items"]}) == 25


def test_edit(client, users, admin, person):
    change = {**PERSON, "full_name": "New Name", "email": "New.Qtest@example.com", "department": "IT"}
    response = client.put(f"{URL}/{person}", json={**change, "is_admin": True, "password": "hacked1"})
    assert response.status_code == 200
    saved = client.get(f"{URL}/{person}").json()
    assert (saved["full_name"], saved["email"], saved["department"]) == ("New Name", "new.qtest@example.com", "IT")
    assert saved["is_admin"] is False
    login(client, "new.qtest@example.com")


def test_edit_rejects_bad_or_taken_values(client, admin, person):
    bad = client.put(f"{URL}/{person}", json={**PERSON, "phone": "123"})
    assert bad.status_code == 422 and list(bad.json()["errors"]) == ["phone"]
    taken = client.put(f"{URL}/{person}", json={**PERSON, "email": admin})
    assert taken.status_code == 409 and "email" in taken.json()["errors"]


def test_changing_email_cancels_reset_link(client, users, admin, person, monkeypatch):
    monkeypatch.setattr(mailer, "send_reset_link", lambda *_: None)
    client.post("/api/auth/forgot-password", json={"email": PERSON["email"]})
    pending = select(PasswordReset).where(PasswordReset.registration_id == person)
    assert users.scalar(pending)
    client.put(f"{URL}/{person}", json={**PERSON, "email": "moved.qtest@example.com"})
    assert users.scalar(pending) is None
