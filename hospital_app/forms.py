# hospital_app/forms.py
from flask_wtf import FlaskForm
from wtforms import (
    StringField, PasswordField, SubmitField, TextAreaField,
    SelectField, DateField, DateTimeField, BooleanField
)
from wtforms.validators import DataRequired, Length, Optional, Email

class LoginForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")

class PatientForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired()])
    dob = DateField("DOB (YYYY-MM-DD)", validators=[Optional()])
    gender = SelectField("Gender", choices=[("", ""), ("Male","Male"), ("Female","Female"), ("Other","Other")])
    contact = StringField("Contact", validators=[Optional(), Length(max=50)])
    address = TextAreaField("Address", validators=[Optional()])
    notes = TextAreaField("Notes", validators=[Optional()])
    submit = SubmitField("Save")

class DoctorForm(FlaskForm):
    """
    Doctor form extended with optional user creation fields:
    - create_user: checkbox to create a login for the doctor
    - username, password: credentials for the new doctor user
    """
    name = StringField("Name", validators=[DataRequired()])
    specialty = StringField("Specialty", validators=[Optional()])
    contact = StringField("Contact", validators=[Optional()])
    email = StringField("Email", validators=[Optional(), Email()])

    # Optional fields to create a linked user account for the doctor
    create_user = BooleanField("Create login for doctor?")
    username = StringField("Doctor username", validators=[Optional(), Length(min=3, max=80)])
    password = PasswordField("Doctor password", validators=[Optional(), Length(min=6)])

    submit = SubmitField("Save")

class AppointmentForm(FlaskForm):
    patient_id = SelectField("Patient", coerce=int, validators=[DataRequired()])
    doctor_id = SelectField("Doctor", coerce=int, validators=[DataRequired()])
    date_time = DateTimeField("Date & Time (YYYY-MM-DD HH:MM)", format="%Y-%m-%d %H:%M", validators=[DataRequired()])
    reason = StringField("Reason", validators=[Optional(), Length(max=250)])
    submit = SubmitField("Book")

class PrescriptionForm(FlaskForm):
    notes = TextAreaField("Prescription / Notes", validators=[DataRequired()])
    submit = SubmitField("Save")
