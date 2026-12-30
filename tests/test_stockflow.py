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
        }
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
        }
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
        }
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
        }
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
        }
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
        }
    )

    order_id = order_response.json()["order_id"]

    # First cancellation
    first_response = client.patch(
        f"/orders/{order_id}/cancel"
    )
    assert first_response.status_code == 200

    # Second cancellation
    second_response = client.patch(
        f"/orders/{order_id}/cancel"
    )
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Order is already cancelled"

    # Stock should remain 10, not increase to 12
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

    # First GET: fetches from MySQL and stores in Redis
    first_response = client.get(f"/products/{product_id}")

    # Second GET: should fetch from Redis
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

    # Populate Redis cache
    client.get(f"/products/{product_id}")

    # Update product
    update_response = client.put(
        f"/products/{product_id}",
        json={
            "name": "Updated Laptop",
            "price": 60000,
            "stock_quantity": 8,
            "description": "Updated laptop"
        }
    )

    # Fetch product again
    get_response = client.get(f"/products/{product_id}")

    assert update_response.status_code == 200
    assert get_response.json()["name"] == "Updated Laptop"
    assert get_response.json()["price"] == 60000