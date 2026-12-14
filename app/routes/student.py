from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from ..extensions import db
from ..forms import TicketForm
from ..models import STATUSES, Ticket

student_bp = Blueprint("student", __name__)


def student_required(view):
    from functools import wraps

    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)

    return wrapper


@student_bp.route("/dashboard")
@student_required
def dashboard():
    counts = dict(
        db.session.query(Ticket.status, func.count(Ticket.id)).filter_by(user_id=current_user.id).group_by(Ticket.status).all()
    )
    stats = {s: counts.get(s, 0) for s in STATUSES}
    recent = Ticket.query.filter_by(user_id=current_user.id).order_by(Ticket.updated_at.desc()).limit(5).all()
    return render_template("student/dashboard.html", stats=stats, total=sum(stats.values()), recent=recent)


@student_bp.route("/tickets")
@student_required
def my_tickets():
    status = request.args.get("status", "")
    query = Ticket.query.filter_by(user_id=current_user.id)
    if status in STATUSES:
        query = query.filter_by(status=status)
    tickets = query.order_by(Ticket.created_at.desc()).all()
    return render_template("student/tickets.html", tickets=tickets, statuses=STATUSES, selected=status)


@student_bp.route("/tickets/new", methods=["GET", "POST"])
@student_required
def new_ticket():
    form = TicketForm()
    if form.validate_on_submit():
        ticket = Ticket(
            title=form.title.data.strip(),
            description=form.description.data.strip(),
            category=form.category.data,
            priority=form.priority.data,
            user_id=current_user.id,
        )
        db.session.add(ticket)
        db.session.commit()
        flash(f"Ticket #{ticket.id} submitted.", "success")
        return redirect(url_for("student.ticket_detail", ticket_id=ticket.id))
    return render_template("student/new_ticket.html", form=form)


@student_bp.route("/tickets/<int:ticket_id>")
@student_required
def ticket_detail(ticket_id):
    ticket = db.session.get(Ticket, ticket_id)
    if ticket is None or ticket.user_id != current_user.id:
        abort(404)
    return render_template("student/ticket_detail.html", ticket=ticket)
