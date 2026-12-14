# Brew & Bloom: Premium Artisan Café Website

A Flask + SQLite café website with a menu, reservations, contact form, gallery lightbox and a secure admin panel.

## Features
- Home, Menu (JS category filter), About, Gallery (lightbox), Reservation and Contact pages
- Reservations and contact enquiries validated server-side and saved to SQLite
- Admin: login, dashboard counts, reservation status updates and deletion, enquiry viewer, menu add/edit/delete
- Security: hashed passwords (Werkzeug), session login, CSRF tokens on every form, env-based secrets
- Animations: hero entrance, slow hero zoom, scroll reveals, card hover, smooth scroll; respects `prefers-reduced-motion`
- Database created and seeded automatically on first run

## Setup
```bash
python -m venv venv
# Windows:
venv\Scripts\activate
# Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

The database file is created at `instance/brew_bloom.db`.

## Demo admin login
- URL: http://127.0.0.1:5000/admin/login
- Username: `admin`
- Password: `Demo@12345`

**Change this password before any production use.** Set `ADMIN_USERNAME` and `ADMIN_PASSWORD` as environment variables before the first run, or delete `instance/brew_bloom.db` after changing them so the account is recreated.

## Configuration (environment variables)
| Variable | Purpose | Default |
|---|---|---|
| `SECRET_KEY` | Session and CSRF signing | dev value (set a real one in production) |
| `DATABASE_URL` | Any SQLAlchemy URL | `sqlite:///instance/brew_bloom.db` |
| `ADMIN_USERNAME` | Admin account name, created on first run | `admin` |
| `ADMIN_PASSWORD` | Admin password, created on first run | `Demo@12345` |

## Running tests
```bash
python -m pytest -q
```

## Deployment (any WSGI host)
```bash
pip install -r requirements.txt
export SECRET_KEY="a-long-random-string"
export ADMIN_PASSWORD="a-strong-password"
gunicorn "app:create_app()" --bind 0.0.0.0:8000 --workers 2
```
Put it behind Nginx or your host's proxy and serve HTTPS. Point `DATABASE_URL` at a persistent path or another database if needed.

## Project structure
```
app.py            Application factory, routes, admin panel
models.py         SQLAlchemy models
requirements.txt  Dependencies
.env.example      Environment variable template
templates/        Jinja2 templates (base, pages, admin/)
static/css        Stylesheet
static/js         Front-end behaviour
static/images     Place your photography here
tests/            Pytest suite
instance/         SQLite database (created automatically)
```

## Adding photography
The site uses colour panels as placeholders. Add photos to `static/images/` and replace the `.hero-img`, `.card-img` and `.gallery-tile` backgrounds with `background-image` URLs.
