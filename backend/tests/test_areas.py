from sqlalchemy import func, select, update

from app import mailer
from app.models import Announcement, Registration, SupportRequest
from tests.test_admin import PERSON, URL, admin, login, person, register  # noqa: F401

ACCESS = {"is_admin": False, "is_active": True}


def attempt(client, email, password="first-pass"):
    return client.post("/api/auth/login", json={"email": email, "password": password})


def test_one_login_reports_the_kind_of_account(client, admin, person):
    assert attempt(client, admin).json()["is_admin"] is True
    assert attempt(client, PERSON["email"]).json()["is_admin"] is False


def test_end_user_cannot_use_super_admin_features(client, person):
    login(client, PERSON["email"])
    text = {"title": "T", "body": "B"}
    for method, url, body in [
        ("GET", "/api/admin/summary", None),
        ("GET", "/api/admin/activity", None),
        ("GET", "/api/admin/requests", None),
        ("PUT", "/api/admin/requests/1", {"status": "Resolved"}),
        ("PUT", f"{URL}/{person}/access", {"is_admin": True, "is_active": True}),
        ("POST", "/api/announcements", text),
        ("DELETE", "/api/announcements/1", None),
    ]:
        assert client.request(method, url, json=body).status_code == 403, url


def test_blocking_signs_out_and_stops_login(client, users, admin, person):
    login(client, PERSON["email"])
    user_cookie = client.cookies["registration_session"]
    login(client, admin)
    blocked = client.put(f"{URL}/{person}/access", json={**ACCESS, "is_active": False})
    assert blocked.json()["is_active"] is False
    admin_cookie = client.cookies["registration_session"]
    client.cookies.clear()
    client.cookies.set("registration_session", user_cookie)
    assert client.get("/api/auth/me").status_code == 401
    assert attempt(client, PERSON["email"]).status_code == 403
    client.cookies.clear()
    client.cookies.set("registration_session", admin_cookie)
    client.put(f"{URL}/{person}/access", json=ACCESS)
    login(client, PERSON["email"])


def test_super_admin_cannot_lock_themselves_out(client, users, admin):
    own_id = client.get("/api/auth/me").json()["id"]
    assert client.put(f"{URL}/{own_id}/access", json=ACCESS).status_code == 400
    assert client.get("/api/admin/summary").status_code == 200


def test_request_from_start_to_reply(client, admin, person):
    login(client, PERSON["email"])
    bad = client.post("/api/requests", json={"subject": " ", "message": "Help"})
    assert bad.status_code == 422 and list(bad.json()["errors"]) == ["subject"]
    made = client.post("/api/requests", json={"subject": "Printer", "message": "Line 1\nLine 2"})
    assert made.status_code == 201 and made.json()["status"] == "Open"
    request_id = made.json()["id"]

    login(client, admin)
    assert client.get("/api/requests").status_code == 403
    listed = client.get("/api/admin/requests", params={"status": "Open"}).json()["items"]
    assert listed[0]["person"]["email"] == PERSON["email"]
    body = {"status": "Resolved", "reply": "Fixed"}
    assert client.put(f"/api/admin/requests/{request_id}", json=body).status_code == 200
    assert client.put(f"/api/admin/requests/{request_id}", json={"status": "Bad"}).status_code == 422

    login(client, PERSON["email"])
    mine = client.get("/api/requests").json()["items"]
    assert [(r["status"], r["reply"]) for r in mine] == [("Resolved", "Fixed")]


def test_people_only_see_their_own_requests(client, person):
    login(client, PERSON["email"])
    client.post("/api/requests", json={"subject": "Mine", "message": "Private"})
    register(client, email="other.qtest@example.com")
    login(client, "other.qtest@example.com")
    assert client.get("/api/requests").json()["total"] == 0


def test_unresolved_requests_are_limited(client, users, person):
    login(client, PERSON["email"])
    users.add_all(
        SupportRequest(registration_id=person, subject="S", message="M") for _ in range(20)
    )
    users.flush()
    assert client.post("/api/requests", json={"subject": "S", "message": "M"}).status_code == 409


def test_announcements_and_activity(client, admins, admin, person):
    made = client.post("/api/announcements", json={"title": "Holiday", "body": "Closed Friday"})
    assert made.status_code == 201
    client.put(f"{URL}/{person}", json={**PERSON, "department": "IT"})
    client.put(f"{URL}/{person}", json={**PERSON, "department": "IT"})  # No change, no entry
    entries = client.get("/api/admin/activity").json()["items"]
    assert [entry["action"] for entry in entries[:2]] == [
        f"Edited {PERSON['email']}: department",
        "Published announcement: Holiday",
    ]
    login(client, PERSON["email"])
    assert client.get("/api/announcements").json()["items"][0]["title"] == "Holiday"
    login(client, admin)
    assert client.delete(f"/api/announcements/{made.json()['id']}").status_code == 204
    left = select(func.count()).where(Announcement.id == made.json()["id"])
    assert admins.scalar(left) == 0


def test_summary_counts(client, users, admin, person):
    before = client.get("/api/admin/summary").json()
    users.execute(update(Registration).where(Registration.id == person).values(is_active=False))
    after = client.get("/api/admin/summary").json()
    assert after["blocked"] == before["blocked"] + 1
    assert sum(d["people"] for d in after["departments"]) == after["end_users"] + after["super_admins"]


def test_profile_and_password_change(client, person):
    login(client, PERSON["email"])
    other_session = client.cookies["registration_session"]
    login(client, PERSON["email"])
    saved = client.put(
        "/api/auth/profile",
        json={"full_name": "Renamed", "phone": "9000000000", "email": "x@example.com", "is_admin": True},
    ).json()
    assert (saved["full_name"], saved["email"], saved["is_admin"]) == ("Renamed", PERSON["email"], False)

    url = "/api/auth/change-password"
    wrong = client.post(url, json={"current_password": "nope", "password": "second-pass"})
    assert wrong.status_code == 400 and "current_password" in wrong.json()["errors"]
    right = client.post(url, json={"current_password": "first-pass", "password": "second-pass"})
    assert right.status_code == 200
    assert client.get("/api/auth/me").status_code == 200
    client.cookies.clear()
    client.cookies.set("registration_session", other_session)
    assert client.get("/api/auth/me").status_code == 401
    assert attempt(client, PERSON["email"], "second-pass").status_code == 200


def test_accounts_change_roles_in_the_shared_database(client, admins, users, admin, person):
    login(client, PERSON["email"])
    client.post("/api/requests", json={"subject": "Printer", "message": "Help"})
    old_cookie = client.cookies["registration_session"]
    login(client, admin)
    moved = client.put(f"{URL}/{person}/access", json={"is_admin": True, "is_active": True}).json()
    assert (moved["id"], moved["is_admin"]) == (person, True)
    assert users.get(Registration, person).is_admin is True
    assert admins.get(Registration, person).email == PERSON["email"]
    # Their request is kept, and the email cannot be registered a second time.
    assert client.get("/api/admin/requests").json()["items"][0]["person"]["id"] == person
    again = client.post("/api/registrations", json={**PERSON, "password": "first-pass"})
    assert again.status_code == 409
    client.cookies.clear()
    client.cookies.set("registration_session", old_cookie)
    assert client.get("/api/auth/me").status_code == 401

    login(client, admin)
    back = client.put(f"{URL}/{person}/access", json=ACCESS).json()
    assert (back["id"], back["is_admin"]) == (person, False)
    assert admins.get(Registration, person).is_admin is False
    login(client, PERSON["email"])
    assert client.get("/api/requests").json()["total"] == 1


def test_super_admin_account_features(client, admin, monkeypatch):
    links = []
    monkeypatch.setattr(mailer, "send_reset_link", lambda _email, link: links.append(link))
    saved = client.put("/api/auth/profile", json={"full_name": "Boss", "phone": "9000000000"})
    assert saved.json()["full_name"] == "Boss"
    client.post("/api/auth/forgot-password", json={"email": admin})
    body = {"token": links[0].split("#token=")[1], "password": "second-pass"}
    assert client.post("/api/auth/reset-password", json=body).status_code == 200
    assert client.get("/api/auth/me").status_code == 401
    assert attempt(client, admin, "second-pass").status_code == 200
    assert client.post("/api/auth/logout").status_code == 204


def test_failed_edit_leaves_no_log_entry(client, admin, person):
    before = client.get("/api/admin/activity").json()["total"]
    assert client.put(f"{URL}/{person}", json={**PERSON, "email": admin}).status_code == 409
    assert client.get("/api/admin/activity").json()["total"] == before
    assert client.get(f"{URL}/{person}").json()["email"] == PERSON["email"]
