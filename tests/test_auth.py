from app.users.models import User
from app.models import db


def test_login_page_loads(client):
    response = client.get("/users/login")
    assert response.status_code == 200


def test_register_page_loads(client):
    response = client.get("/users/register")
    assert response.status_code == 200


def test_user_registration(client, app):
    response = client.post(
        "/users/register",
        data={
            "username": "testuser",
            "email": "test@test.com",
            "password": "password123",
            "confirm_password": "password123"
        },
        follow_redirects=True
    )

    with app.app_context():
        user = User.query.filter_by(username="testuser").first()
        assert user is not None
        assert user.email == "test@test.com"


def test_login_and_logout(client, app):
    from app import bcrypt

    with app.app_context():
        user = User(
            username="loginuser",
            email="login@test.com"
        )
        user.password = bcrypt.generate_password_hash("password123").decode("utf-8")
        db.session.add(user)
        db.session.commit()

    response = client.post(
        "/users/login",
        data={
            "username": "loginuser",
            "password": "password123"
        },
        follow_redirects=True
    )

    assert b"Welcome" in response.data

    response = client.get("/users/logout", follow_redirects=True)
    assert b"Login" in response.data
