import pytest
import requests

from config import BASE_URL, TIMEOUT, VALID_USER


@pytest.fixture
def api():
    session = requests.Session()
    session.headers.update({"Content-Type": "application/json"})
    return session


@pytest.fixture(scope="session")
def auth_session():
    response = requests.post(
        f"{BASE_URL}/auth/login",
        json=VALID_USER,
        timeout=TIMEOUT,
    )
    response.raise_for_status()
    data = response.json()
    return {
        "access_token": data["accessToken"],
        "refresh_token": data["refreshToken"],
        "user_id": data["id"],
        "username": data["username"],
    }


@pytest.fixture
def auth_headers(auth_session):
    return {"Authorization": f"Bearer {auth_session['access_token']}"}
