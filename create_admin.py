# create_admin.py
"""
Run this file with "Run Python File" in VS Code to create an admin user.
Edit username/password below, save, and run.
"""
from hospital_app import create_app, db
from hospital_app.models import User

USERNAME = "admin"
PASSWORD = "secretpassword"

app = create_app()
with app.app_context():
    if User.query.filter_by(username=USERNAME).first():
        print(f"User {USERNAME} already exists.")
    else:
        user = User(username=USERNAME, role="admin")
        user.set_password(PASSWORD)
        db.session.add(user)
        db.session.commit()
        print(f"Created admin user: {USERNAME}")
