from app.models import Ticket
from tests.conftest import TICKET, login


def test_student_creates_ticket(client, student):
    login(client, student.email)
    r = client.post("/tickets/new", data=TICKET, follow_redirects=True)
    assert b"submitted" in r.data and b"Wi-Fi not working" in r.data
    t = Ticket.query.one()
    assert t.status == "Open" and t.priority == "High" and t.user_id == student.id


def test_ticket_validation(client, student):
    login(client, student.email)
    r = client.post("/tickets/new", data={**TICKET, "title": "x"})
    assert b"is-invalid" in r.data
    assert Ticket.query.count() == 0


def test_invalid_category_rejected(client, student):
    login(client, student.email)
    client.post("/tickets/new", data={**TICKET, "category": "Hacking"})
    assert Ticket.query.count() == 0


def test_student_sees_only_own_tickets(client, student, other_student):
    login(client, student.email)
    client.post("/tickets/new", data=TICKET)
    client.get("/logout")
    login(client, other_student.email, "secret123")
    assert b"Wi-Fi not working" not in client.get("/tickets").data
    assert client.get("/tickets/1").status_code == 404


def test_student_cannot_open_admin(client, student):
    login(client, student.email)
    assert client.get("/admin/").status_code == 403


def test_admin_cannot_use_student_dashboard(client, admin):
    login(client, admin.email)
    assert client.get("/dashboard").status_code == 403


def test_full_flow_admin_reply_visible_to_student(client, student, admin):
    login(client, student.email)
    client.post("/tickets/new", data=TICKET)
    client.get("/logout")

    login(client, admin.email)
    assert b"Wi-Fi not working" in client.get("/admin/tickets").data
    r = client.post("/admin/tickets/1", data={"status": "In Progress", "message": "Technician assigned."}, follow_redirects=True)
    assert b"Ticket updated" in r.data
    client.get("/logout")

    login(client, student.email)
    page = client.get("/tickets/1").data
    assert b"Technician assigned." in page and b"In Progress" in page


def test_admin_filter(client, student, admin):
    login(client, student.email)
    client.post("/tickets/new", data=TICKET)
    client.get("/logout")
    login(client, admin.email)
    assert b"Wi-Fi not working" in client.get("/admin/tickets?status=Open").data
    assert b"Wi-Fi not working" not in client.get("/admin/tickets?status=Closed").data
