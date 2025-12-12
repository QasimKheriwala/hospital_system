# hospital_app/routes.py
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, login_required, logout_user, current_user
from .models import User, Patient, Doctor, Appointment, Prescription
from .forms import LoginForm, PatientForm, DoctorForm, AppointmentForm, PrescriptionForm
from . import db
from datetime import datetime

auth_bp = Blueprint("auth", __name__)
main_bp = Blueprint("main", __name__)

# ---- AUTH ----
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash("Logged in successfully.", "success")
            return redirect(url_for("main.dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template("login.html", form=form)

@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out.", "info")
    return redirect(url_for("auth.login"))

# helper
def admin_required(func):
    from functools import wraps
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin():
            flash("Admin access required.", "warning")
            return redirect(url_for("main.dashboard"))
        return func(*args, **kwargs)
    return wrapper

# ---- DASHBOARD (now exposes a DoctorForm for admin quick-add modal) ----
@main_bp.route("/")
@login_required
def dashboard():
    total_patients = Patient.query.count()
    total_doctors = Doctor.query.count()
    upcoming = Appointment.query.filter(Appointment.date_time >= datetime.utcnow()).order_by(Appointment.date_time).limit(5).all()

    # Provide a DoctorForm instance to the dashboard so admin can quick-add via modal
    doctor_form = DoctorForm() if current_user.is_admin() else None
    return render_template("dashboard.html", patients=total_patients, doctors=total_doctors, upcoming=upcoming, doctor_form=doctor_form)

# ---- PATIENT CRUD ----
@main_bp.route("/patients")
@login_required
def list_patients():
    patients = Patient.query.order_by(Patient.created_at.desc()).all()
    return render_template("patients/list.html", patients=patients)

@main_bp.route("/patients/add", methods=["GET", "POST"])
@login_required
def add_patient():
    form = PatientForm()
    if form.validate_on_submit():
        p = Patient(
            name=form.name.data,
            dob=form.dob.data,
            gender=form.gender.data,
            contact=form.contact.data,
            address=form.address.data,
            notes=form.notes.data
        )
        db.session.add(p)
        db.session.commit()
        flash("Patient added.", "success")
        return redirect(url_for("main.list_patients"))
    return render_template("patients/form.html", form=form, action="Add")

@main_bp.route("/patients/<int:pid>/edit", methods=["GET", "POST"])
@login_required
def edit_patient(pid):
    p = Patient.query.get_or_404(pid)
    form = PatientForm(obj=p)
    if form.validate_on_submit():
        form.populate_obj(p)
        db.session.commit()
        flash("Patient updated.", "success")
        return redirect(url_for("main.list_patients"))
    return render_template("patients/form.html", form=form, action="Edit")

@main_bp.route("/patients/<int:pid>/delete", methods=["POST"])
@login_required
def delete_patient(pid):
    p = Patient.query.get_or_404(pid)
    db.session.delete(p)
    db.session.commit()
    flash("Patient deleted.", "info")
    return redirect(url_for("main.list_patients"))

# ---- DOCTOR CRUD (improved add_doctor to optionally create a login) ----
@main_bp.route("/doctors")
@login_required
def list_doctors():
    doctors = Doctor.query.order_by(Doctor.created_at.desc()).all()
    return render_template("doctors/list.html", doctors=doctors)

@main_bp.route("/doctors/add", methods=["GET", "POST"])
@login_required
@admin_required
def add_doctor():
    """
    Add a doctor record. If the form's 'create_user' is checked and username/password provided,
    create a corresponding User with role='doctor' and link doctor_id.
    """
    form = DoctorForm()
    if form.validate_on_submit():
        # create Doctor record
        d = Doctor(
            name=form.name.data,
            specialty=form.specialty.data,
            contact=form.contact.data,
            email=form.email.data
        )
        db.session.add(d)
        db.session.commit()  # commit to get d.id

        # Optionally create a User account for the doctor
        if form.create_user.data:
            username = form.username.data.strip() if form.username.data else None
            password = form.password.data
            if not username or not password:
                flash("Username and password required to create doctor login.", "warning")
                # rollback the doctor creation if you prefer, or allow doctor without login.
                # We'll keep the doctor but inform admin.
            else:
                # Check username uniqueness
                if User.query.filter_by(username=username).first():
                    flash("Username already exists - doctor created without login. Choose a different username.", "warning")
                else:
                    user = User(username=username, role="doctor", doctor_id=d.id)
                    user.set_password(password)
                    db.session.add(user)
                    db.session.commit()
                    flash(f"Doctor created and user '{username}' added.", "success")
                    return redirect(url_for("main.list_doctors"))

        flash("Doctor added.", "success")
        return redirect(url_for("main.list_doctors"))

    return render_template("doctors/form.html", form=form, action="Add")

@main_bp.route("/doctors/<int:did>/edit", methods=["GET", "POST"])
@login_required
@admin_required
def edit_doctor(did):
    d = Doctor.query.get_or_404(did)
    form = DoctorForm(obj=d)
    # Do not pre-fill user fields when editing doctor info
    form.create_user.data = False
    if form.validate_on_submit():
        d.name = form.name.data
        d.specialty = form.specialty.data
        d.contact = form.contact.data
        d.email = form.email.data
        db.session.commit()
        flash("Doctor updated.", "success")
        return redirect(url_for("main.list_doctors"))
    return render_template("doctors/form.html", form=form, action="Edit")

@main_bp.route("/doctors/<int:did>/delete", methods=["POST"])
@login_required
@admin_required
def delete_doctor(did):
    d = Doctor.query.get_or_404(did)
    # optionally delete linked user too
    try:
        linked_user = User.query.filter_by(doctor_id=d.id).first()
        if linked_user:
            db.session.delete(linked_user)
    except Exception:
        pass
    db.session.delete(d)
    db.session.commit()
    flash("Doctor (and linked user if any) deleted.", "info")
    return redirect(url_for("main.list_doctors"))

# ---- APPOINTMENTS ----
@main_bp.route("/appointments")
@login_required
def list_appointments():
    if current_user.is_admin():
        appointments = Appointment.query.order_by(Appointment.date_time.desc()).all()
    elif current_user.is_doctor():
        appointments = Appointment.query.filter_by(doctor_id=current_user.doctor_id).order_by(Appointment.date_time.desc()).all()
    else:
        appointments = []
    return render_template("appointments/list.html", appointments=appointments)

@main_bp.route("/appointments/add", methods=["GET", "POST"])
@login_required
def add_appointment():
    form = AppointmentForm()
    form.patient_id.choices = [(p.id, p.name) for p in Patient.query.order_by(Patient.name).all()]
    form.doctor_id.choices = [(d.id, d.name) for d in Doctor.query.order_by(Doctor.name).all()]

    if current_user.is_doctor():
        form.doctor_id.data = current_user.doctor_id

    if form.validate_on_submit():
        appt = Appointment(
            patient_id=form.patient_id.data,
            doctor_id=form.doctor_id.data,
            date_time=form.date_time.data,
            reason=form.reason.data
        )
        db.session.add(appt)
        db.session.commit()
        flash("Appointment booked.", "success")
        return redirect(url_for("main.list_appointments"))
    return render_template("appointments/form.html", form=form, action="Book")

@main_bp.route("/appointments/<int:aid>/cancel", methods=["POST"])
@login_required
def cancel_appointment(aid):
    appt = Appointment.query.get_or_404(aid)
    appt.status = "canceled"
    db.session.commit()
    flash("Appointment canceled.", "info")
    return redirect(url_for("main.list_appointments"))

# ---- PRESCRIPTIONS ----
@main_bp.route("/appointments/<int:aid>/prescriptions", methods=["GET", "POST"])
@login_required
def manage_prescriptions(aid):
    appt = Appointment.query.get_or_404(aid)
    form = PrescriptionForm()
    if form.validate_on_submit():
        pr = Prescription(appointment_id=appt.id, notes=form.notes.data)
        db.session.add(pr)
        db.session.commit()
        flash("Prescription saved.", "success")
        return redirect(url_for("main.manage_prescriptions", aid=aid))
    prescriptions = appt.prescriptions
    return render_template("prescriptions/list.html", appt=appt, prescriptions=prescriptions, form=form)
