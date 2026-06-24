import requests

from config import (
    BASE_URL,
    EXISTING_CART_ID,
    NONEXISTENT_CART_ID,
    TIMEOUT,
)


class TestCartsRead:
    def test_get_carts_by_user(self, api, auth_session):
        user_id = auth_session["user_id"]
        response = api.get(f"{BASE_URL}/carts/user/{user_id}", timeout=TIMEOUT)

        assert response.status_code == 200
        body = response.json()
        assert isinstance(body["carts"], list)
        assert body["total"] >= 0
        for cart in body["carts"]:
            assert cart["userId"] == user_id

    def test_get_cart_by_id(self, api):
        response = api.get(f"{BASE_URL}/carts/{EXISTING_CART_ID}", timeout=TIMEOUT)

        assert response.status_code == 200
        body = response.json()
        assert body["id"] == EXISTING_CART_ID
        assert isinstance(body["products"], list)
        assert body["totalProducts"] == len(body["products"])
        assert body["totalQuantity"] == sum(p["quantity"] for p in body["products"])


class TestCartsWrite:
    def test_create_cart(self, api, auth_session):
        payload = {
            "userId": auth_session["user_id"],
            "products": [
                {"id": 1, "quantity": 2},
                {"id": 144, "quantity": 1},
            ],
        }
        response = api.post(f"{BASE_URL}/carts/add", json=payload, timeout=TIMEOUT)

        assert response.status_code == 201
        body = response.json()
        assert body["id"] > 0
        assert body["userId"] == auth_session["user_id"]
        assert body["totalProducts"] == 2
        assert body["totalQuantity"] == 3
        assert len(body["products"]) == 2

    def test_update_cart(self, api):
        response = api.put(
            f"{BASE_URL}/carts/{EXISTING_CART_ID}",
            json={
                "merge": True,
                "products": [{"id": 2, "quantity": 1}],
            },
            timeout=TIMEOUT,
        )

        assert response.status_code == 200
        body = response.json()
        assert body["id"] == EXISTING_CART_ID
        product_ids = {p["id"] for p in body["products"]}
        assert 2 in product_ids

    def test_delete_cart(self, api):
        response = api.delete(
            f"{BASE_URL}/carts/{EXISTING_CART_ID}",
            timeout=TIMEOUT,
        )

        assert response.status_code == 200
        body = response.json()
        assert body["id"] == EXISTING_CART_ID
        assert body["isDeleted"] is True
        assert body["deletedOn"]


class TestCartsNegative:
    def test_get_nonexistent_cart(self, api):
        response = api.get(
            f"{BASE_URL}/carts/{NONEXISTENT_CART_ID}",
            timeout=TIMEOUT,
        )

        assert response.status_code == 404
        assert "not found" in response.json()["message"].lower()

    def test_create_cart_without_user_id(self, api):
        response = api.post(
            f"{BASE_URL}/carts/add",
            json={"products": [{"id": 1, "quantity": 1}]},
            timeout=TIMEOUT,
        )

        assert response.status_code == 400
        assert response.json()["message"] == "User id is required"

    def test_update_cart_invalid_body(self, api):
        response = api.put(
            f"{BASE_URL}/carts/{EXISTING_CART_ID}",
            json={"products": "invalid"},
            timeout=TIMEOUT,
        )

        assert response.status_code == 400
        assert "products must be array" in response.json()["message"]

    def test_create_cart_negative_quantity(self, api, auth_session):
        response = api.post(
            f"{BASE_URL}/carts/add",
            json={
                "userId": auth_session["user_id"],
                "products": [{"id": 1, "quantity": -1}],
            },
            timeout=TIMEOUT,
        )

        body = response.json()
        assert response.status_code == 201
        assert body["products"][0]["quantity"] == -1
        assert body["total"] < 0
