#!/usr/bin/env python3
"""Bootstrap an initial admin user.

Run the script and follow the prompts to provide username, full name and password.

# Recommended: run from the repository root, e.g. `python -m scripts.bootstrap_admin` or
# `python scripts/bootstrap_admin.py` (both work). When run directly, the script will
# add the project root to `sys.path` so imports like `from db_connection import engine` resolve correctly.

# Only create if no admin exists
python scripts/bootstrap_admin.py --if-none
"""

import sys
from pathlib import Path

# Ensure project root is on sys.path when running `python scripts/bootstrap_admin.py`.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import argparse
import getpass
from sqlmodel import select, Session
from db_connection import engine
from db_models.models import Admin
from utils.hash import get_password_hash


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create an Admin user")
    parser.add_argument("--if-none", action="store_true", help="Only create if no admin exists")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    with Session(engine) as session:
        if args.if_none:
            existing = session.exec(select(Admin)).first()
            if existing:
                print(f"Admin exists (id={existing.id}, username={existing.username}). Skipping creation.")
                return

        # Prompt for username and ensure it is unique
        while True:
            username = input("Username [admin]: ").strip() or "admin"
            existing_user = session.exec(select(Admin).where(Admin.username == username)).first()
            if existing_user:
                print(f"Admin with username '{username}' already exists (id={existing_user.id}).")
                try_again = input("Try a different username? [y/N] ").strip().lower()
                if try_again == "y":
                    continue
                else:
                    return
            break

        full_name = input("Full name [Admin]: ").strip() or "Admin"

        # Prompt for password with confirmation (no echo)
        while True:
            password = getpass.getpass("Password: ")
            if not password:
                print("Password cannot be empty.")
                continue
            password_confirm = getpass.getpass("Confirm password: ")
            if password != password_confirm:
                print("Passwords do not match. Try again.")
                continue
            break

        new_admin = Admin(
            username=username,
            full_name=full_name,
            hashed_password=get_password_hash(password),
        )
        session.add(new_admin)
        session.commit()
        session.refresh(new_admin)
        print(f"Created admin id={new_admin.id}, username={new_admin.username}")


if __name__ == "__main__":
    main()
