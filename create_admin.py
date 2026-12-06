"""Create the initial administrator account from the command line.

Usage: python create_admin.py
"""
import getpass
import sqlite3
import sys

import database
from app import app, validate_registration, hash_password



def main():
    username = input("Admin username: ").strip()
    email = input("Admin email: ").strip()
    password = getpass.getpass("Admin password: ")
    confirm = getpass.getpass("Confirm password: ")

    errors = validate_registration(username, email, password, confirm)
    if errors:
        print("\n".join(errors))
        sys.exit(1)

    with app.app_context():
        db = database.get_db()
        try:
            db.execute(
                "INSERT INTO users (username, email, password_hash, role) "
                "VALUES (?, ?, ?, 'admin')",
                (username, email, hash_password(password)))
            db.commit()
        except sqlite3.IntegrityError:
            print("That username or email already exists.")
            sys.exit(1)
    print(f"Administrator '{username}' created.")


if __name__ == "__main__":
    main()
