# AutoPassport

Verified vehicle maintenance log built for **Computer Networks Project 01 (ITU Lahore)** — Phase 1.

Car owners can register cars and view service history. Only workshop admins can search cars by VIN and add, edit, or delete service logs.

## Tech Stack

- Python 3.12, FastAPI, Uvicorn
- PostgreSQL 16, SQLAlchemy (`psycopg2-binary`)
- `bcrypt`, `PyJWT` (HttpOnly cookies), `cryptography` (Fernet), HMAC-SHA256
- Python `socket` module

## Setup & Run (WSL / Linux)

1. **Start PostgreSQL and create the DB:**
   ```bash
   sudo service postgresql start
   sudo -u postgres psql -c "CREATE USER autopassport WITH PASSWORD 'yourpassword';"
   sudo -u postgres psql -c "CREATE DATABASE autopassport OWNER autopassport;"
   ```

2. **Create `.env`:**
   ```bash
   cp .env.example .env
   ```
   Fill in your DB password, secret keys, and LAN IP (`hostname -I`).

3. **Install dependencies & create an admin:**
   ```bash
   cd backend
   python3.12 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   python3 seed_admin.py
   ```

4. **Run the API:**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000
   ```
   Swagger UI is at `http://127.0.0.1:8000/docs`.

## Main Routes (`/api/v1`)

- **System:** `/health`, `/whoami`
- **Auth:** `/auth/register`, `/auth/login`, `/auth/logout`, `/auth/me`, `/auth/change-password`
- **Vehicles (owner):** `/vehicles`, `/vehicles/{id}`, `/vehicles/{id}/logs`
- **Admin (workshop):** `/admin/vehicles`, `/admin/vehicles/{id}/logs`, `/admin/logs/{id}`

## Socket Programs

```bash
cd sockets
python3 server.py 0.0.0.0      # or 127.0.0.1 for localhost-only
python3 client.py <server IP>
```
