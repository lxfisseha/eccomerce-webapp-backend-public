# FastAPI Ecommerce Backend ✅

A small, modular ecommerce backend built with **FastAPI** and **SQLModel**. It includes user and admin authentication (OTP-based for users and username/password for admins), product management, categories, product images, shopping cart, orders, reviews, and simple file upload handling. Alembic is used for database migrations and SQLite is the default development database.

---

## 🔧 Features

- User signup with phone-number OTP verification ✅
- Admin login (OAuth2 password flow) 🔐
- JWT-based authentication (access tokens) for protected routes
- Product management (CRUD) with categories and images
- Cart APIs for customers
- Orders with status updates and payment method selection
- Reviews and review image uploads
- File upload and storage in `uploads/` with basic validation
- Database migrations using Alembic

---

## 🧰 Tech Stack

- Python 3.11+ (recommended)
- FastAPI
- SQLModel (SQLAlchemy)
- Alembic for migrations
- PyJWT for JWT tokens
- pwdlib / passlib for password hashing
- Uvicorn for development server

See `requirements.txt` for full dependency versions.

---

## 🚀 Quick start

1. Clone the repo

```bash
git clone <repo-url>
cd backend
```

2. Create a virtual environment and install dependencies

```bash
python -m venv .venv
# Windows
.\.venv\Scripts\Activate.ps1   # or .\.venv\Scripts\activate
pip install -r requirements.txt
```

3. Run database migrations

```bash
python scripts/run_migrations.py
```

4. Bootstrap an initial admin (interactive)

```bash
python scripts/bootstrap_admin.py
# or to only create when no admin exists:
python scripts/bootstrap_admin.py --if-none
```

5. (Optional) Seed development data (idempotent)

```bash
python scripts/seed_dev_data.py
```

6. Run the development server

```bash
# Preferred (via fastapi-cli):
fastapi dev main.py

# Or with uvicorn:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Open API docs at:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

---

## ⚙️ Configuration

- Default database: `sqlite:///./eccomerce.db` (see `db_connection.py`).
- JWT settings located in `utils/token.py`:
  - `SECRET_KEY` (currently hardcoded) — **replace with an environment variable in production**
  - `ALGORITHM` (HS256)
  - `ACCESS_TOKEN_EXPIRE_MINUTES` (30)

Recommended: set your own `DATABASE_URL` and `SECRET_KEY` before deploying.

---

## 🗂️ Project structure (summary)

- `main.py` – app instantiation and router registration
- `db_connection.py` – SQLModel engine and session deps
- `db_models/models.py` – SQLModel model definitions (User, Admin, Product, Order, Cart, Review, etc.)
- `routes/` – FastAPI routers (auth, admin, products, cart, orders, reviews, shop, product_images, product_categories)
- `services/` – business logic and DB operations
- `uploads/` – stored image files (product_images, review_images, shop_logos)
- `alembic/` – migration files

---

## 🔐 Authentication flows

User (customer):
- `POST /user/signup` — create account with `full_name` and `phone_number` (returns public user data)
- `POST /user/request-otp` — generate OTP for an existing user (OTP printed to console in this implementation)
- `POST /user/token` — verify OTP (`phone_number` + `otp_code`) and receive a JWT access token
- Protected endpoints: send `Authorization: Bearer <token>` header

Admin:
- `POST /admin/login` — OAuth2 password login (form data: `username`, `password`) returns JWT token
- Creating a new admin currently requires an authenticated admin (see note below about bootstrapping)

Token: JWT signed with HS256, expires in 30 minutes by default.

> Note: In production, do not hardcode the `SECRET_KEY` inside source files.

---

## 📁 File uploads

- Product images -> `uploads/product_images/` (max size: 1 MB)
- Review images -> `uploads/review_images/` (max size: 1 MB)
- Shop logos -> `uploads/shop_logos/` (max size: 100 KB)

Uploads are stored on disk; uploaded files are validated by content-type and size in their respective service functions.

Example curl to upload a product image:

```bash
curl -X POST "http://127.0.0.1:8000/product-images/" \
  -F "product_id=1" \
  -F "images=@/path/to/image.jpg"
```

---

## 📦 Key endpoints (short list)

- Auth: `POST /user/signup`, `POST /user/request-otp`, `POST /user/token`, `GET /user/me`
- Admin: `POST /admin/login`, `GET /admin/me`, admin CRUD routes
- Products: `GET /products/`, `GET /products/{id}`, `POST /products/`, `PUT /products/{id}`, `DELETE /products/{id}`
- Categories: category CRUD endpoints
- Product images: `POST /product-images/`, `DELETE /product-images/{id}`
- Cart: `POST /cart/`, `POST /cart/items/`, `GET /cart/details/`, `PUT /cart/items/{id}`, `DELETE /cart/items/{id}`
- Orders: `POST /orders/`, `GET /orders/`, `GET /orders/{id}`, `PUT /orders/{id}` (status updates, payment method)
- Reviews: `POST /reviews/`, `GET /reviews/{id}`, `POST /reviews/images/` (upload images)
- Shop: `POST /shop/` (setup), `PUT /shop/{id}`, `GET /shop/{id}`

(See router files under `routes/` for full details and payloads.)

---

## 📬 Postman collection

A Postman collection is included at the project root: `Fastapi Eccomerce Backend.postman_collection.json`. Import it into Postman (File → Import) or use the collection link contained inside the file. The collection expects the API base URL `http://127.0.0.1:8000` by default — update it if your server runs on a different host/port.

Protected routes require the `Authorization: Bearer <token>` header; set this in the collection or using an environment variable in Postman.

---

## 🧪 Bootstrapping an initial admin

Because `/admin/signup` requires an authenticated admin, you can use the bundled script which will prompt interactively for credentials:

```bash
python scripts/bootstrap_admin.py
# or to only create when no admin exists:
python scripts/bootstrap_admin.py --if-none
```

The script prompts for `username` (default: `admin`), `full name` (default: `Admin`) and a password (hidden input + confirmation). If you prefer a non-interactive approach (for CI or automation), you can still create an admin directly using an ad-hoc Python command:

```bash
python -c "from db_connection import engine; from sqlmodel import Session; from db_models.models import Admin; from utils.hash import get_password_hash;\
with Session(engine) as s: a=Admin(username='admin', full_name='Admin', hashed_password=get_password_hash('adminpass')); s.add(a); s.commit(); print('created admin id', a.id)"
```

After creating this admin, login via `POST /admin/login` (form data `username=admin`, `password=adminpass`) to receive an admin JWT.

---

## 🧩 Scripts helper
s
A `scripts/` folder is included to simplify common development tasks:

- `scripts/run_migrations.py` — runs Alembic migrations (defaults to `alembic upgrade head`). Use `--command "<alembic command>"` to pass a custom command.
- `scripts/bootstrap_admin.py` — interactively creates an initial admin user. Run without arguments and the script will prompt for `username` (default: `admin`), `full name` (default: `Admin`) and a password (hidden input). The `--if-none` flag is supported to only run when no admin exists.
- `scripts/seed_dev_data.py` — idempotent development seeder (creates sample categories, products, inventories, users, review data). Safe to run multiple times; it skips seeding when products already exist.
Example usage (Unix):

```bash
# run migrations and bootstrap admin if needed
python scripts/run_migrations.py
python scripts/bootstrap_admin.py --if-none
python scripts/seed_dev_data.py

# Start the dev server
fastapi dev main.py
```

Example usage (Windows PowerShell):

```powershell
python scripts/run_migrations.py
python scripts/bootstrap_admin.py --if-none
python scripts/seed_dev_data.py

# Start the dev server
fastapi dev main.py
```

Note: Ensure you run these commands from the repository root so imports and Alembic find the correct paths.

---

## ⚠️ Notes & Tips

- Default DB is SQLite for development; for production use PostgreSQL / MySQL and set `DATABASE_URL` accordingly and run Alembic migrations.
- Replace `SECRET_KEY` before deploying.
- Image files are stored on disk under `uploads/` — ensure the service has write permissions.
- To add features or change behavior, see `services/` for business logic and `routes/` for API surface.

---

## 🤝 Contributing

Contributions are welcome. Open an issue or submit a PR and follow the project style. Add tests where applicable.

---
