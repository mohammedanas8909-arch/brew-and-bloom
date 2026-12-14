"""Brew & Bloom café website: Flask application factory, routes and admin panel.

Run locally:  python app.py
Deploy:       gunicorn "app:create_app()"
"""
import os
import re
import secrets
from datetime import date, datetime, time as dtime
from functools import wraps

from flask import (Flask, abort, current_app, flash, redirect, render_template,
                   request, session, url_for)
from sqlalchemy.exc import SQLAlchemyError

from models import AdminUser, ContactEnquiry, MenuCategory, MenuItem, Reservation, db

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_RE = re.compile(r"^\+?[0-9 ()-]{7,20}$")
STATUSES = ["Pending", "Confirmed", "Seated", "Cancelled"]
DEMO_PASSWORD = "Demo@12345"

SEED_MENU = {
    "Espresso": [
        ("Classic Espresso", "A double shot pulled to a crema-topped finish.", 180),
        ("Ristretto", "Shorter, sweeter and more intense.", 200),
    ],
    "Signature Coffee": [
        ("Brew & Bloom Latte", "House espresso, oat milk and rose-honey foam.", 320),
        ("Cardamom Cortado", "Single origin with cardamom and warm milk.", 290),
    ],
    "Cold Coffee": [
        ("Nitro Cold Brew", "Steeped for 18 hours and poured under nitrogen.", 280),
        ("Coconut Cold Brew", "Cold brew with coconut milk and vanilla.", 310),
    ],
    "Tea": [
        ("Jasmine Pearl", "Hand-rolled green tea with floral notes.", 220),
        ("Masala Chai", "Slow-brewed with ginger and cardamom.", 150),
    ],
    "Desserts": [
        ("Dark Chocolate Mousse", "Espresso-kissed and served chilled.", 260),
    ],
    "Bakery": [
        ("Almond Croissant", "Laminated butter pastry, twice baked.", 190),
        ("Sourdough Toast", "Local sourdough with cultured butter.", 160),
    ],
}


def csrf_token():
    """Return the per-session CSRF token, creating it on first use."""
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not session.get("admin_id"):
            return redirect(url_for("admin_login"))
        return view(*args, **kwargs)
    return wrapper


def safe_commit():
    """Commit the session; roll back and report False on database errors."""
    try:
        db.session.commit()
        return True
    except SQLAlchemyError:
        db.session.rollback()
        current_app.logger.exception("Database write failed")
        return False


def validate_reservation(form):
    errors = {}
    name = form.get("name", "").strip()
    email = form.get("email", "").strip()
    phone = form.get("phone", "").strip()
    special = form.get("special_requests", "").strip()[:500]
    if not 2 <= len(name) <= 120:
        errors["name"] = "Please enter your name."
    if not EMAIL_RE.match(email):
        errors["email"] = "Please enter a valid email address."
    if not PHONE_RE.match(phone):
        errors["phone"] = "Please enter a valid phone number."
    res_date = None
    try:
        res_date = date.fromisoformat(form.get("date", ""))
        if res_date < date.today():
            errors["date"] = "Reservation date cannot be in the past."
    except ValueError:
        errors["date"] = "Please choose a valid date."
    res_time = form.get("time", "")
    try:
        t = datetime.strptime(res_time, "%H:%M").time()
        if not dtime(9, 0) <= t <= dtime(21, 30):
            errors["time"] = "We take bookings between 09:00 and 21:30."
    except ValueError:
        errors["time"] = "Please choose a valid time."
    guests = form.get("guests", type=int)
    if guests is None or not 1 <= guests <= 12:
        errors["guests"] = "Guests must be between 1 and 12."
    data = dict(name=name, email=email, phone=phone, date=res_date,
                time=res_time, guests=guests, special_requests=special)
    return data, errors


def validate_contact(form):
    errors = {}
    name = form.get("name", "").strip()
    email = form.get("email", "").strip()
    message = form.get("message", "").strip()
    if not 2 <= len(name) <= 120:
        errors["name"] = "Please enter your name."
    if not EMAIL_RE.match(email):
        errors["email"] = "Please enter a valid email address."
    if not 10 <= len(message) <= 2000:
        errors["message"] = "Your message should be 10 to 2000 characters."
    return dict(name=name, email=email, message=message), errors


def init_db(app):
    """Create tables and seed menu plus demo admin on first run."""
    db.create_all()
    if not MenuCategory.query.first():
        for cat_name, items in SEED_MENU.items():
            cat = MenuCategory(name=cat_name)
            db.session.add(cat)
            for name, desc, price in items:
                db.session.add(MenuItem(name=name, description=desc, price=price, category=cat))
    if not AdminUser.query.first():
        admin = AdminUser(username=app.config["ADMIN_USERNAME"])
        admin.set_password(app.config["ADMIN_PASSWORD"])
        db.session.add(admin)
        if app.config["ADMIN_PASSWORD"] == DEMO_PASSWORD:
            app.logger.warning("Demo admin password in use. Change it before production.")
    db.session.commit()


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)
    default_db = "sqlite:///" + os.path.join(app.instance_path, "brew_bloom.db")
    app.config.update(
        SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
        SQLALCHEMY_DATABASE_URI=os.environ.get("DATABASE_URL", default_db),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        ADMIN_USERNAME=os.environ.get("ADMIN_USERNAME", "admin"),
        ADMIN_PASSWORD=os.environ.get("ADMIN_PASSWORD") or DEMO_PASSWORD,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    app.jinja_env.globals["csrf_token"] = csrf_token

    def photo(rel):
        """Return the URL for an image in static/, trying common extensions in order."""
        for ext in (".jpg", ".jpeg", ".png", ".webp", ".svg"):
            if os.path.exists(os.path.join(app.static_folder, rel + ext)):
                return url_for("static", filename=rel + ext)
        return url_for("static", filename="images/menu/placeholder.svg")

    def menu_image(name):
        """Return the picture for a menu item, or a placeholder if none exists."""
        return photo("images/menu/" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-"))

    app.jinja_env.globals["photo"] = photo
    app.jinja_env.globals["menu_image"] = menu_image
    with app.app_context():
        init_db(app)

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            sent = request.form.get("csrf_token", "")
            if not sent or not secrets.compare_digest(sent, session.get("_csrf", "")):
                abort(400, "Invalid or missing security token. Please reload the page and try again.")

    @app.errorhandler(404)
    def not_found(_):
        return render_template("404.html"), 404

    # ---------- public pages ----------
    @app.route("/")
    def index():
        featured = MenuItem.query.order_by(MenuItem.id).limit(3).all()
        return render_template("index.html", featured=featured)

    @app.route("/menu")
    def menu():
        categories = MenuCategory.query.order_by(MenuCategory.id).all()
        return render_template("menu.html", categories=categories)

    @app.route("/about")
    def about():
        return render_template("about.html")

    @app.route("/gallery")
    def gallery():
        return render_template("gallery.html")

    @app.route("/reservation", methods=["GET", "POST"])
    def reservation():
        values, errors = {}, {}
        if request.method == "POST":
            data, errors = validate_reservation(request.form)
            if not errors:
                db.session.add(Reservation(**data))
                if safe_commit():
                    flash("Thank you! Your table request has been received. We will confirm shortly.", "success")
                    return redirect(url_for("reservation"))
                flash("We could not save your reservation. Please try again.", "error")
            values = request.form
        return render_template("reservation.html", values=values, errors=errors,
                               today=date.today().isoformat())

    @app.route("/contact", methods=["GET", "POST"])
    def contact():
        values, errors = {}, {}
        if request.method == "POST":
            data, errors = validate_contact(request.form)
            if not errors:
                db.session.add(ContactEnquiry(**data))
                if safe_commit():
                    flash("Thanks for getting in touch. We will reply soon.", "success")
                    return redirect(url_for("contact"))
                flash("We could not send your message. Please try again.", "error")
            values = request.form
        return render_template("contact.html", values=values, errors=errors)

    # ---------- admin ----------
    @app.route("/admin/login", methods=["GET", "POST"])
    def admin_login():
        if request.method == "POST":
            user = AdminUser.query.filter_by(username=request.form.get("username", "").strip()).first()
            if user and user.check_password(request.form.get("password", "")):
                session.clear()
                session["admin_id"] = user.id
                return redirect(url_for("admin_dashboard"))
            flash("Invalid username or password.", "error")
        return render_template("admin/login.html")

    @app.route("/admin/logout", methods=["POST"])
    @login_required
    def admin_logout():
        session.clear()
        return redirect(url_for("admin_login"))

    @app.route("/admin")
    @login_required
    def admin_dashboard():
        edit_id = request.args.get("edit", type=int)
        editing = db.session.get(MenuItem, edit_id) if edit_id else None
        return render_template(
            "admin/dashboard.html",
            total_reservations=Reservation.query.count(),
            total_enquiries=ContactEnquiry.query.count(),
            reservations=Reservation.query.order_by(Reservation.date, Reservation.time).all(),
            enquiries=ContactEnquiry.query.order_by(ContactEnquiry.created_at.desc()).all(),
            menu_items=MenuItem.query.order_by(MenuItem.category_id, MenuItem.id).all(),
            categories=MenuCategory.query.order_by(MenuCategory.id).all(),
            editing=editing,
            statuses=STATUSES,
        )

    @app.route("/admin/reservations/<int:rid>/status", methods=["POST"])
    @login_required
    def reservation_status(rid):
        r = db.session.get(Reservation, rid) or abort(404)
        status = request.form.get("status")
        if status in STATUSES:
            r.status = status
            if not safe_commit():
                flash("Could not update status.", "error")
        return redirect(url_for("admin_dashboard"))

    def delete_record(model, rid, label):
        obj = db.session.get(model, rid) or abort(404)
        db.session.delete(obj)
        if safe_commit():
            flash(f"{label} deleted.", "success")
        else:
            flash(f"Could not delete {label.lower()}.", "error")
        return redirect(url_for("admin_dashboard"))

    @app.route("/admin/reservations/<int:rid>/delete", methods=["POST"])
    @login_required
    def reservation_delete(rid):
        return delete_record(Reservation, rid, "Reservation")

    @app.route("/admin/enquiries/<int:eid>/delete", methods=["POST"])
    @login_required
    def enquiry_delete(eid):
        return delete_record(ContactEnquiry, eid, "Enquiry")

    @app.route("/admin/menu/<int:mid>/delete", methods=["POST"])
    @login_required
    def menu_delete(mid):
        return delete_record(MenuItem, mid, "Menu item")

    @app.route("/admin/menu/save", methods=["POST"])
    @login_required
    def menu_save():
        mid = request.form.get("id", type=int)
        name = request.form.get("name", "").strip()
        desc = request.form.get("description", "").strip()[:500]
        price = request.form.get("price", type=int)
        cat = db.session.get(MenuCategory, request.form.get("category_id", type=int) or 0)
        if not name or cat is None or price is None or not 0 <= price <= 10000:
            flash("Please complete every menu field with a valid price.", "error")
            return redirect(url_for("admin_dashboard", edit=mid) if mid else url_for("admin_dashboard"))
        item = db.session.get(MenuItem, mid) if mid else MenuItem()
        if item is None:
            abort(404)
        item.name, item.description, item.price, item.category = name, desc, price, cat
        if not mid:
            db.session.add(item)
        if safe_commit():
            flash("Menu item saved.", "success")
        else:
            flash("Could not save menu item.", "error")
        return redirect(url_for("admin_dashboard"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1", port=int(os.environ.get("PORT", 5000)))
