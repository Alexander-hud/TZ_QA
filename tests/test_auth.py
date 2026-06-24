import requests

from config import BASE_URL, INVALID_PASSWORD, TIMEOUT, VALID_USER


class TestAuthLogin:
    def test_login_success(self, api):
        response = api.post(
            f"{BASE_URL}/auth/login",
            json=VALID_USER,
            timeout=TIMEOUT,
        )

        assert response.status_code == 200
        body = response.json()
        assert body["username"] == VALID_USER["username"]
        assert body["id"] > 0
        assert body["accessToken"]
        assert body["refreshToken"]

    def test_login_invalid_password(self, api):
        response = api.post(
            f"{BASE_URL}/auth/login",
            json={**VALID_USER, "password": INVALID_PASSWORD},
            timeout=TIMEOUT,
        )

        assert response.status_code == 400
        assert response.json()["message"] == "Invalid credentials"


class TestAuthMe:
    def test_get_current_user_with_token(self, api, auth_session, auth_headers):
        response = api.get(
            f"{BASE_URL}/auth/me",
            headers=auth_headers,
            timeout=TIMEOUT,
        )

        assert response.status_code == 200
        body = response.json()
        assert body["id"] == auth_session["user_id"]
        assert body["username"] == auth_session["username"]
        assert "accessToken" not in body

    def test_get_current_user_without_token(self, api):
        response = api.get(f"{BASE_URL}/auth/me", timeout=TIMEOUT)

        assert response.status_code == 401
        assert response.json()["message"] == "Access Token is required"
