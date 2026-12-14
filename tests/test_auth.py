from app.models import User
from tests.conftest import login

REG = {"name": "New Student", "student_id": "S100", "email": "new@campus.edu", "password": "secret123", "confirm": "secret123"}


def test_home_page(client):
    assert b"Campus Help Desk" in client.get("/").data


def test_register_success(client, app):
    r = client.post("/register", data=REG, follow_redirects=True)
    assert b"Account created" in r.data
    assert User.query.filter_by(email="new@campus.edu").first().role == "student"


def test_register_duplicate_email(client, student):
    r = client.post("/register", data={**REG, "email": student.email})
    assert b"already registered" in r.data


def test_register_password_mismatch(client):
    r = client.post("/register", data={**REG, "confirm": "different"})
    assert b"Passwords must match" in r.data


def test_login_logout(client, student):
    r = login(client, student.email)
    assert b"Hello" in r.data
    r = client.get("/logout", follow_redirects=True)
    assert b"logged out" in r.data


def test_login_wrong_password(client, student):
    r = login(client, student.email, "bad-password")
    assert b"Incorrect email or password" in r.data


def test_protected_page_redirects(client):
    r = client.get("/dashboard")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_open_redirect_blocked(client, student):
    r = client.post("/login?next=//evil.com", data={"email": student.email, "password": "secret123"})
    assert "evil.com" not in r.headers["Location"]
