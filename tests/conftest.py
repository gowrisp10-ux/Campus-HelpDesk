import pytest

from app import create_app
from app.extensions import db
from app.models import User
from config import TestConfig


@pytest.fixture()
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture()
def client(app):
    return app.test_client()


def make_user(name="Test Student", email="student@campus.edu", password="secret123", role="student", sid="S001"):
    user = User(name=name, email=email, role=role, student_id=sid if role == "student" else None)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return user


@pytest.fixture()
def student(app):
    return make_user()


@pytest.fixture()
def other_student(app):
    return make_user(name="Other", email="other@campus.edu", sid="S002")


@pytest.fixture()
def admin(app):
    return make_user(name="Admin", email="admin@campus.edu", role="admin")


def login(client, email, password="secret123"):
    return client.post("/login", data={"email": email, "password": password}, follow_redirects=True)


TICKET = {
    "category": "IT Support",
    "title": "Wi-Fi not working",
    "description": "The Wi-Fi in block C is down since morning.",
    "priority": "High",
}
