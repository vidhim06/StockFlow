
def test_create_product(client):
    response = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "price": 50000,
            "stock_quantity": 10,
            "description": "Dell Laptop"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Laptop"
    assert response.json()["stock_quantity"] == 10


def test_create_order(client):
    product = client.post(
        "/products/",
        json={
            "name": "Mouse",
            "price": 800,
            "stock_quantity": 10,
            "description": "Wireless Mouse"
        }
    ).json()

    response = client.post(
        "/orders/",
        json={
            "product_id": product["product_id"],
            "quantity": 2
        },
        headers={"Idempotency-Key": "test-order-001"}
    )

    assert response.status_code == 201
    assert response.json()["total_price"] == 1600
    assert response.json()["status"] == "placed"


def test_order_reduces_stock(client):
    product = client.post(
        "/products/",
        json={
            "name": "Keyboard",
            "price": 1000,
            "stock_quantity": 5,
            "description": "Mechanical Keyboard"
        }
    ).json()

    client.post(
        "/orders/",
        json={
            "product_id": product["product_id"],
            "quantity": 2
        },
        headers={"Idempotency-Key": "test-order-002"}
    )

    response = client.get(
        f"/products/{product['product_id']}"
    )

    assert response.json()["stock_quantity"] == 3


def test_insufficient_stock(client):
    product = client.post(
        "/products/",
        json={
            "name": "Monitor",
            "price": 12000,
            "stock_quantity": 1,
            "description": "LED Monitor"
        }
    ).json()

    response = client.post(
        "/orders/",
        json={
            "product_id": product["product_id"],
            "quantity": 5
        },
        headers={"Idempotency-Key": "test-order-003"}
    )

    assert response.status_code == 400


def test_cancel_order_restores_stock(client):
    product = client.post(
        "/products/",
        json={
            "name": "Headphones",
            "price": 2000,
            "stock_quantity": 10,
            "description": "Bluetooth Headphones"
        }
    ).json()

    order = client.post(
        "/orders/",
        json={
            "product_id": product["product_id"],
            "quantity": 3
        },
        headers={"Idempotency-Key": "test-order-004"}
    ).json()

    response = client.patch(
        f"/orders/{order['order_id']}/cancel"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "cancelled"

    updated_product = client.get(
        f"/products/{product['product_id']}"
    ).json()

    assert updated_product["stock_quantity"] == 10


def test_order_for_nonexistent_product(client):
    response = client.post(
        "/orders/",
        json={
            "product_id": 9999,
            "quantity": 1
        },
        headers={"Idempotency-Key": "test-order-005"}
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Product not found"


def test_cancel_order_twice(client):
    product_response = client.post(
        "/products/",
        json={
            "name": "Keyboard",
            "price": 1500,
            "stock_quantity": 10,
            "description": "Mechanical keyboard"
        }
    )

    product_id = product_response.json()["product_id"]

    order_response = client.post(
        "/orders/",
        json={
            "product_id": product_id,
            "quantity": 2
        },
        headers={"Idempotency-Key": "test-order-006"}
    )

    order_id = order_response.json()["order_id"]

    first_response = client.patch(
        f"/orders/{order_id}/cancel"
    )
    assert first_response.status_code == 200

    second_response = client.patch(
        f"/orders/{order_id}/cancel"
    )
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Order is already cancelled"

    product_check = client.get(f"/products/{product_id}")
    assert product_check.json()["stock_quantity"] == 10


def test_update_product(client):
    response = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "price": 50000,
            "stock_quantity": 10,
            "description": "Old laptop"
        }
    )

    product_id = response.json()["product_id"]

    update_response = client.put(
        f"/products/{product_id}",
        json={
            "name": "Updated Laptop",
            "price": 55000,
            "stock_quantity": 15,
            "description": "Updated laptop"
        }
    )

    assert update_response.status_code == 200
    assert update_response.json()["name"] == "Updated Laptop"
    assert update_response.json()["price"] == 55000
    assert update_response.json()["stock_quantity"] == 15


def test_delete_product(client):
    response = client.post(
        "/products/",
        json={
            "name": "Mouse",
            "price": 800,
            "stock_quantity": 20,
            "description": "Wireless mouse"
        }
    )

    product_id = response.json()["product_id"]

    delete_response = client.delete(
        f"/products/{product_id}"
    )

    assert delete_response.status_code == 200

    get_response = client.get(
        f"/products/{product_id}"
    )

    assert get_response.status_code == 404


def test_product_is_cached(client):
    response = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "price": 50000,
            "stock_quantity": 10,
            "description": "Test laptop"
        }
    )

    product_id = response.json()["product_id"]

    first_response = client.get(f"/products/{product_id}")
    second_response = client.get(f"/products/{product_id}")

    assert first_response.status_code == 200
    assert second_response.status_code == 200
    assert first_response.json() == second_response.json()


def test_product_cache_invalidated_after_update(client):
    response = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "price": 50000,
            "stock_quantity": 10,
            "description": "Test laptop"
        }
    )

    product_id = response.json()["product_id"]

    client.get(f"/products/{product_id}")

    update_response = client.put(
        f"/products/{product_id}",
        json={
            "name": "Updated Laptop",
            "price": 60000,
            "stock_quantity": 8,
            "description": "Updated laptop"
        }
    )

    get_response = client.get(f"/products/{product_id}")

    assert update_response.status_code == 200
    assert get_response.json()["name"] == "Updated Laptop"
    assert get_response.json()["price"] == 60000

def test_duplicate_order_prevention(client):
    product = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "price": 50000,
            "stock_quantity": 10,
            "description": "Test laptop"
        }
    ).json()

    headers = {"Idempotency-Key": "same-order-001"}

    order_data = {
        "product_id": product["product_id"],
        "quantity": 2
    }

    # First request
    first_response = client.post(
        "/orders/",
        json=order_data,
        headers=headers
    )

    # Retry with the same key
    second_response = client.post(
        "/orders/",
        json=order_data,
        headers=headers
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201

    # Both responses should contain the same order ID
    assert first_response.json()["order_id"] == second_response.json()["order_id"]

    # Stock should decrease only once
    updated_product = client.get(
        f"/products/{product['product_id']}"
    ).json()

    assert updated_product["stock_quantity"] == 8

def test_idempotency_key_with_different_order_details(client):
    product = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "price": 50000,
            "stock_quantity": 10,
            "description": "Test laptop"
        }
    ).json()

    headers = {"Idempotency-Key": "same-key-002"}

    first_response = client.post(
        "/orders/",
        json={
            "product_id": product["product_id"],
            "quantity": 2
        },
        headers=headers
    )

    second_response = client.post(
        "/orders/",
        json={
            "product_id": product["product_id"],
            "quantity": 5
        },
        headers=headers
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 409

    updated_product = client.get(
        f"/products/{product['product_id']}"
    ).json()

    assert updated_product["stock_quantity"] == 8

def test_order_status_progression(client):
    product = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "price": 50000,
            "stock_quantity": 10,
            "description": "Test laptop"
        }
    ).json()

    order = client.post(
        "/orders/",
        json={
            "product_id": product["product_id"],
            "quantity": 1
        },
        headers={"Idempotency-Key": "status-test-001"}
    ).json()

    order_id = order["order_id"]

    for status in ["processing", "shipped", "delivered"]:
        response = client.patch(
            f"/orders/{order_id}/status",
            json={"status": status}
        )

        assert response.status_code == 200
        assert response.json()["status"] == status

def test_cannot_cancel_shipped_order(client):
    product = client.post(
        "/products/",
        json={
            "name": "Laptop",
            "price": 50000,
            "stock_quantity": 10,
            "description": "Test laptop"
        }
    ).json()

    order = client.post(
        "/orders/",
        json={
            "product_id": product["product_id"],
            "quantity": 2
        },
        headers={"Idempotency-Key": "status-test-002"}
    ).json()

    order_id = order["order_id"]

    # Move order to processing
    client.patch(
        f"/orders/{order_id}/status",
        json={"status": "processing"}
    )

    # Move order to shipped
    client.patch(
        f"/orders/{order_id}/status",
        json={"status": "shipped"}
    )

    # Attempt cancellation
    response = client.patch(
        f"/orders/{order_id}/cancel"
    )

    assert response.status_code == 400
    assert "Cannot cancel" in response.json()["detail"]

    # Stock must remain reduced
    updated_product = client.get(
        f"/products/{product['product_id']}"
    ).json()

    assert updated_product["stock_quantity"] == 8

def test_user_registration(client):
    response = client.post(
        "/auth/register",
        json={
            "username": "testuser",
            "email": "testuser@example.com",
            "password": "TestPass123!"
        }
    )

    assert response.status_code == 201
    assert response.json()["username"] == "testuser"
    assert response.json()["email"] == "testuser@example.com"
    assert "hashed_password" not in response.json()

def test_user_login(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "pytest@example.com",
            "password": "TestPass123!"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_with_wrong_password(client):
    response = client.post(
        "/auth/login",
        json={
            "email": "pytest@example.com",
            "password": "WrongPassword123!"
        }
    )

    assert response.status_code == 401

def test_products_require_authentication(client):
    client.headers.pop("Authorization", None)

    response = client.get("/products/")

    assert response.status_code in (401, 403)