#!/usr/bin/env python3
"""Seed development data (idempotent).

Usage:
  python scripts/seed_dev_data.py
  python -m scripts.seed_dev_data
  python scripts/seed_dev_data.py --force                 # re-create seed data
  python scripts/seed_dev_data.py --create-admin --username admin --password adminpass

The script is safe to run multiple times; by default it will skip when products
already exist. Use `--force` to delete existing seeded products and recreate them.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Ensure project root is on sys.path when running `python scripts/seed_dev_data.py`
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from sqlmodel import Session, select
from db_connection import engine
from db_models.models import (
    Admin,
    Category,
    Product,
    ProductImage,
    User,
    Review,
)
from utils.hash import get_password_hash


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Seed development data (idempotent)")
    parser.add_argument("--force", action="store_true", help="Delete existing seeded products and recreate them")
    parser.add_argument(
        "--create-admin",
        action="store_true",
        help="Create an initial admin non-interactively if not present (requires --username and --password)",
    )
    parser.add_argument("--username", default="admin", help="Admin username when using --create-admin")
    parser.add_argument("--full-name", dest="full_name", default="Admin", help="Admin full name when using --create-admin")
    parser.add_argument("--password", default="adminpass", help="Admin password when using --create-admin")
    return parser.parse_args()


def clear_seeded_products(session: Session) -> None:
    # Remove reviews, product images,  product-category links, products
    # Simpler approach: delete Review, ProductImage,  Product rows.
    session.exec("DELETE FROM review")
    session.exec("DELETE FROM productimage")
    session.exec("DELETE FROM product_category_link")
    session.exec("DELETE FROM product")
    session.commit()


def seed(args: argparse.Namespace) -> None:
    with Session(engine) as session:
        if args.force:
            print("--force specified: clearing existing seeded product data...")
            clear_seeded_products(session)

        existing_product = session.exec(select(Product)).first()
        if existing_product and not args.force:
            print("Products already exist — skipping seeding. Use --force to recreate.")
            return

        admin = session.exec(select(Admin)).first()
        if not admin:
            if args.create_admin:
                print(f"No admin found — creating admin '{args.username}'...")
                admin = Admin(username=args.username, full_name=args.full_name, hashed_password=get_password_hash(args.password))
                session.add(admin)
                session.commit()
                session.refresh(admin)
            else:
                print("No admin found — run `scripts/bootstrap_admin.py` first or pass --create-admin. Skipping seeding.")
                return

        # Create categories
        electronics = Category(name="Electronics", description="Gadgets and devices")
        clothing = Category(name="Clothing", description="Apparel and accessories")
        home = Category(name="Home", description="Home and kitchen")
        session.add_all([electronics, clothing, home])
        session.commit()
        session.refresh(electronics)
        session.refresh(clothing)
        session.refresh(home)

        # Products
        p1 = Product(
            name="Smartphone X",
            description="A modern smartphone with a great camera and battery life.",
            price=699.0,
            admin_id=admin.id,
        )
        p1.categories.append(electronics)

        p2 = Product(
            name="Basic T-Shirt",
            description="Comfortable cotton t-shirt (unisex).",
            price=19.99,
            admin_id=admin.id,
        )
        p2.categories.append(clothing)

        p3 = Product(
            name="Coffee Maker",
            description="12-cup programmable coffee maker.",
            price=49.95,
            admin_id=admin.id,
        )
        p3.categories.append(home)

        session.add_all([p1, p2, p3])
        session.commit()
        session.refresh(p1)
        session.refresh(p2)
        session.refresh(p3)



        # Product images (sample file paths in uploads/)
        img1 = ProductImage(product_id=p1.id, image_url="product_images/smartphone.jpg")
        img2 = ProductImage(product_id=p2.id, image_url="product_images/tshirt.jpg")
        img3 = ProductImage(product_id=p3.id, image_url="product_images/coffeemaker.jpg")
        session.add_all([img1, img2, img3])

        # Users
        u1 = User(full_name="Alice Example", phone_number="+10000000001", is_verified=True)
        u2 = User(full_name="Bob Example", phone_number="+10000000002", is_verified=False)
        session.add_all([u1, u2])
        session.commit()
        session.refresh(u1)
        session.refresh(u2)

        # Reviews
        r1 = Review(user_id=u1.id, product_id=p1.id, msg="Love this phone!", rating=5)
        r2 = Review(user_id=u2.id, product_id=p2.id, msg="Nice shirt for the price.", rating=4)
        session.add_all([r1, r2])

        session.commit()

        print("Seeding complete: categories, products,  images, users, reviews.")


def main() -> None:
    args = parse_args()
    seed(args)


if __name__ == "__main__":
    main()
