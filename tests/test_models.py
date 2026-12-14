from app.extensions import db
from app.models import Response, Ticket
from tests.conftest import make_user


def test_password_is_hashed(app):
    user = make_user()
    assert user.password_hash != "secret123"
    assert user.check_password("secret123")
    assert not user.check_password("wrong")


def test_admin_flag(app):
    assert make_user(role="admin", email="a@x.edu").is_admin
    assert not make_user(email="s@x.edu", sid="S9").is_admin


def test_ticket_defaults_and_relationships(app, student, admin):
    ticket = Ticket(title="Lost book", description="Library card issue", category="Library", user_id=student.id)
    db.session.add(ticket)
    db.session.commit()
    assert ticket.status == "Open"
    assert ticket.priority == "Medium"
    assert ticket.created_at is not None
    db.session.add(Response(message="Looking into it", ticket_id=ticket.id, user_id=admin.id))
    db.session.commit()
    assert len(ticket.responses) == 1
    assert ticket.author.email == student.email
