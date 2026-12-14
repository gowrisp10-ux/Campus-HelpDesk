from functools import wraps

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from sqlalchemy import func

from ..extensions import db
from ..forms import AdminResponseForm
from ..models import CATEGORIES, PRIORITIES, STATUSES, Response, Ticket

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapper(*args, **kwargs):
        if not current_user.is_admin:
            abort(403)
        return view(*args, **kwargs)

    return wrapper


@admin_bp.route("/")
@admin_required
def dashboard():
    counts = dict(db.session.query(Ticket.status, func.count(Ticket.id)).group_by(Ticket.status).all())
    stats = {s: counts.get(s, 0) for s in STATUSES}
    recent = Ticket.query.order_by(Ticket.created_at.desc()).limit(8).all()
    return render_template("admin/dashboard.html", stats=stats, total=sum(stats.values()), recent=recent)


@admin_bp.route("/tickets")
@admin_required
def tickets():
    status = request.args.get("status", "")
    category = request.args.get("category", "")
    priority = request.args.get("priority", "")
    query = Ticket.query
    if status in STATUSES:
        query = query.filter_by(status=status)
    if category in CATEGORIES:
        query = query.filter_by(category=category)
    if priority in PRIORITIES:
        query = query.filter_by(priority=priority)
    items = query.order_by(Ticket.created_at.desc()).all()
    return render_template(
        "admin/tickets.html", tickets=items, statuses=STATUSES, categories=CATEGORIES, priorities=PRIORITIES,
        sel_status=status, sel_category=category, sel_priority=priority,
    )


@admin_bp.route("/tickets/<int:ticket_id>", methods=["GET", "POST"])
@admin_required
def ticket_detail(ticket_id):
    ticket = db.session.get(Ticket, ticket_id)
    if ticket is None:
        abort(404)
    form = AdminResponseForm(status=ticket.status)
    if form.validate_on_submit():
        message = (form.message.data or "").strip()
        changed = False
        if message:
            db.session.add(Response(message=message, ticket_id=ticket.id, user_id=current_user.id))
            changed = True
        if form.status.data != ticket.status:
            ticket.status = form.status.data
            changed = True
        if changed:
            from datetime import datetime

            ticket.updated_at = datetime.utcnow()
            db.session.commit()
            flash("Ticket updated.", "success")
        else:
            flash("Nothing to update.", "info")
        return redirect(url_for("admin.ticket_detail", ticket_id=ticket.id))
    return render_template("admin/ticket_detail.html", ticket=ticket, form=form)
