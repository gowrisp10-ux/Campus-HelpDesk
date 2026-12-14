import os

import click
from flask import Flask, render_template

from config import Config

from .extensions import db, login_manager


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    db.init_app(app)
    login_manager.init_app(app)

    from .routes.admin import admin_bp
    from .routes.auth import auth_bp
    from .routes.student import student_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("error.html", code=403, message="You don't have access to this page."), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("error.html", code=404, message="We couldn't find that page."), 404

    @app.template_filter("dt")
    def format_dt(value):
        return value.strftime("%d %b %Y, %H:%M") if value else ""

    status_cls = {"Open": "primary", "In Progress": "warning", "Resolved": "success", "Closed": "secondary"}
    prio_cls = {"Low": "info", "Medium": "warning", "High": "danger"}
    app.jinja_env.globals["status_class"] = lambda s: status_cls.get(s, "secondary")
    app.jinja_env.globals["priority_class"] = lambda p: prio_cls.get(p, "secondary")

    register_cli(app)
    return app


def register_cli(app):
    from .models import User

    @app.cli.command("init-db")
    def init_db():
        """Create all database tables."""
        db.create_all()
        click.echo("Database tables created.")

    @app.cli.command("create-admin")
    @click.option("--email", default=lambda: os.environ.get("ADMIN_EMAIL", "admin@campus.edu"))
    @click.option("--password", default=lambda: os.environ.get("ADMIN_PASSWORD", "Admin@123"))
    @click.option("--name", default="Help Desk Admin")
    def create_admin(email, password, name):
        """Create an administrator account (skips if it already exists)."""
        email = email.strip().lower()
        if User.query.filter_by(email=email).first():
            click.echo("Admin already exists.")
            return
        user = User(name=name, email=email, role="admin")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"Admin created: {email}")
