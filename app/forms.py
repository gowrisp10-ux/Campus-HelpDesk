from flask_wtf import FlaskForm
from wtforms import PasswordField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional, ValidationError

from .models import CATEGORIES, PRIORITIES, STATUSES, User


class RegistrationForm(FlaskForm):
    name = StringField("Full name", validators=[DataRequired(), Length(2, 100)])
    student_id = StringField("Student ID", validators=[DataRequired(), Length(2, 30)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    password = PasswordField("Password", validators=[DataRequired(), Length(6, 64)])
    confirm = PasswordField("Confirm password", validators=[DataRequired(), EqualTo("password", "Passwords must match.")])
    submit = SubmitField("Create account")

    def validate_email(self, field):
        if User.query.filter_by(email=field.data.strip().lower()).first():
            raise ValidationError("This email is already registered.")

    def validate_student_id(self, field):
        if User.query.filter_by(student_id=field.data.strip()).first():
            raise ValidationError("This student ID is already registered.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log in")


class TicketForm(FlaskForm):
    category = SelectField("Category", choices=[(c, c) for c in CATEGORIES], validators=[DataRequired()])
    title = StringField("Title", validators=[DataRequired(), Length(5, 150)])
    description = TextAreaField("Describe the problem", validators=[DataRequired(), Length(10, 5000)])
    priority = SelectField("Priority", choices=[(p, p) for p in PRIORITIES], default="Medium")
    submit = SubmitField("Submit ticket")


class AdminResponseForm(FlaskForm):
    message = TextAreaField("Response", validators=[Optional(), Length(max=5000)])
    status = SelectField("Status", choices=[(s, s) for s in STATUSES])
    submit = SubmitField("Save update")
