# create_doctor_user.py
from hospital_app import create_app, db
from hospital_app.models import User, Doctor

app = create_app()
with app.app_context():
    d = Doctor(name="Dr. Alice", specialty="General", contact="123456", email="alice@example.com")
    db.session.add(d)
    db.session.commit()
    u = User(username="alice", role="doctor", doctor_id=d.id)
    u.set_password("docpass")
    db.session.add(u)
    db.session.commit()
    print("Created doctor Dr. Alice with username 'alice' and password 'docpass'")
