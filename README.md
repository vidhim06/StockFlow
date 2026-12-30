# StockFlow — Reliable Order Processing & Inventory Platform

StockFlow is a backend application built with **Python and FastAPI** to manage products, inventory, and customer orders reliably.

The main goal of this project is to handle inventory safely when multiple order requests arrive simultaneously, preventing stock from being oversold.

## Features

### 1. Product Management
- Create new products.
- Retrieve all products or a product by ID.
- Update product details.
- Delete products.
- Validate product name, price, and stock quantity.

### ### 2. Order Management
- Create orders for available products.
- Calculate total order price automatically.
- Reduce product stock when an order is placed.
- Cancel orders and restore inventory.
- Retrieve all orders or a specific order.

### 3. Inventory Safety
- Uses database transactions to maintain data consistency.
- Uses row-level locking with `SELECT FOR UPDATE` to prevent overselling during concurrent order requests.
- Checks available stock before confirming an order.

### 4. Redis Caching
- Caches product details to reduce repeated database queries.
- Invalidates cached data when product or inventory information changes.
- Handles Redis connection errors without making Redis the source of truth.

### 5. Idempotent Order Creation
- Uses an `Idempotency-Key` request header to prevent duplicate orders.
- Repeated requests with the same key and order details return the existing order.
- Reusing a key with different order details returns a conflict response.

### 6. Order Status Management
- Supports order status progression:
  - Placed → Processing → Shipped → Delivered
- Allows cancellation from eligible statuses.
- Prevents invalid status transitions.
- Restores product stock when an order is successfully cancelled.

### 7. Automated Testing
- Uses Pytest and FastAPI TestClient.
- Includes tests for product management, order processing, inventory updates, caching, idempotency, and order status transitions.
- Current test suite: **15 passing tests**.

## Tech