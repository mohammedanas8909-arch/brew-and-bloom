from datetime import date, timedelta

import pytest

from app import create_app
from models import AdminUser, ContactEnquiry, MenuItem, Reservation, db

TOKEN = "test-token"


@pytest.fixture
def app(tmp_path):
    return create_app({
        "TESTING": True,
        "SECRET_KEY": "test",
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'test.db'}",
    })


@pytest.fixture
def client(app):
    c = app.test_client()
    with c.session_transaction() as s:
        s["_csrf"] = TOKEN
    return c


def test_public_pages_load(client):
    for path in ["/", "/menu", "/about", "/gallery", "/reservation", "/contact"]:
        assert client.get(path).status_code == 200, path


def test_menu_is_seeded_from_database(client):
    assert b"Classic Espresso" in client.get("/menu").data


def test_valid_reservation_is_saved(app, client):
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    resp = client.post("/reservation", data={
        "csrf_token": TOKEN, "name": "Asha Rao", "email": "asha@example.com",
        "phone": "+91 98765 43210", "date": tomorrow, "time": "19:00",
        "guests": "2", "special_requests": "Window seat",
    })
    assert resp.status_code == 302
    with app.app_context():
        assert Reservation.query.count() == 1


def test_past_date_reservation_rejected(app, client):
    yesterday = (date.today() - timedelta(days=1)).isoformat()
    resp = client.post("/reservation", data={
        "csrf_token": TOKEN, "name": "Asha Rao", "email": "asha@example.com",
        "phone": "+91 98765 43210", "date": yesterday, "time": "19:00", "guests": "2",
    })
    assert resp.status_code == 200
    assert b"cannot be in the past" in resp.data
    with app.app_context():
        assert Reservation.query.count() == 0


def test_post_without_csrf_token_is_rejected(client):
    resp = client.post("/contact", data={"name": "X", "email": "x@example.com", "message": "Hello there"})
    assert resp.status_code == 400


def test_contact_enquiry_is_saved(app, client):
    resp = client.post("/contact", data={
        "csrf_token": TOKEN, "name": "Ravi", "email": "ravi@example.com",
        "message": "Do you host private events?",
    })
    assert resp.status_code == 302
    with app.app_context():
        assert ContactEnquiry.query.count() == 1


def test_admin_routes_are_protected(client):
    resp = client.get("/admin")
    assert resp.status_code == 302
    assert "/admin/login" in resp.headers["Location"]


def test_passwords_are_hashed(app):
    with app.app_context():
        admin = AdminUser.query.first()
        assert admin.password_hash != "Demo@12345"
        assert admin.check_password("Demo@12345")


def test_admin_can_login_and_add_menu_item(app, client):
    resp = client.post("/admin/login", data={
        "csrf_token": TOKEN, "username": "admin", "password": "Demo@12345",
    })
    assert resp.status_code == 302
    # A browser gets a fresh token when the dashboard loads after login.
    with client.session_transaction() as s:
        s["_csrf"] = TOKEN
    with app.app_context():
        before = MenuItem.query.count()
    resp = client.post("/admin/menu/save", data={
        "csrf_token": TOKEN, "id": "", "name": "Test Latte", "description": "Test",
        "price": "250", "category_id": "1",
    })
    assert resp.status_code == 302
    with app.app_context():
        assert MenuItem.query.count() == before + 1
