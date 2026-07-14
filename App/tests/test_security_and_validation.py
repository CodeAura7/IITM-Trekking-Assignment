import pytest

from trekking_management_app.app import create_app
from trekking_management_app.extensions import db
from trekking_management_app.models import User, Trek


@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True, SQLALCHEMY_DATABASE_URI="sqlite:///:memory:")

    with app.app_context():
        db.drop_all()
        db.create_all()

    with app.test_client() as client:
        yield client


def test_register_rejects_admin_role(client):
    response = client.post(
        "/register",
        data={
            "username": "hacker",
            "email": "hacker@example.com",
            "password": "secret123",
            "role": "admin",
        },
        follow_redirects=True,
    )

    assert b"Invalid role" in response.data
    assert User.query.filter_by(email="hacker@example.com").count() == 0


def test_staff_registration_is_pending_until_approved(client):
    response = client.post(
        "/register",
        data={
            "username": "staffone",
            "email": "staffone@example.com",
            "password": "secret123",
            "role": "staff",
        },
        follow_redirects=True,
    )

    assert b"Registration successful" in response.data
    staff = User.query.filter_by(email="staffone@example.com").first()
    assert staff is not None
    assert staff.role == "staff"
    assert staff.approval_status == "pending"
