# init_db.py
"""
Run this file with "Run Python File" in VS Code to create database tables.
"""
from hospital_app import create_app, db

app = create_app()
with app.app_context():
    db.create_all()
    print("Database initialized (tables created).")
