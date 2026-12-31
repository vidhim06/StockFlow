# StockFlow — Reliable Order Processing & Inventory Platform

StockFlow is a backend inventory and order management system built with Python and FastAPI. It focuses on reliable order processing, inventory consistency, and preventing stock-related issues when multiple orders are placed simultaneously.

## Problem Statement

In an inventory system, multiple customers may try to purchase the last available units of a product at the same time. Without proper concurrency control, the system may accept more orders than the available stock.

StockFlow addresses this problem using database transactions and row-level locking to maintain accurate inventory levels.

## Tech Stack

- **Language:** Python
- **Framework:** FastAPI
- **Database:** MySQL
- **ORM:** SQLAlchemy
- **Caching:** Redis
- **Authentication:** JWT
- **Password Hashing:** PBKDF2-SHA256
- **Testing:** Pytest

## Features

- Product creation, retrieval, updating, and deletion.
- Order creation with automatic stock deduction.
- Order cancellation with stock restoration.
- Stock validation to prevent orders exceeding available inventory.
- Database transactions and row-level locking for concurrency control.
- Redis caching for product data.
- Cache invalidation when relevant product or order data changes.
- Idempotency keys to prevent duplicate order processing.
- Order status management: placed, processing, shipped, and delivered.
- User registration and login.
- Secure password hashing and JWT-based authentication.
- Protected product and order APIs.
- Automated testing using Pytest.

## Project Structure

```text
StockFlow/
├── app/
│   ├── core/
│   ├── models/
│   ├── routers/
│   ├── schemas/
│   ├── services/
│   ├── database.py
│   ├── redis_client.py
│   └── main.py
├── tests/
│   ├── conftest.py
│   └── test_stockflow.py
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone <https://github.com/vidhim06/StockFlow>
cd StockFlow
```

### 2. Create and activate a virtual environment

```bash
python -m venv venv
```

Windows:

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=mysql+pymysql://username:password@localhost:3306/stockflow
TEST_DATABASE_URL=mysql+pymysql://username:password@localhost:3306/stockflow_test
REDIS_URL=your_redis_connection_url
SECRET_KEY=your_secret_key
```

Configure your MySQL databases and Redis connection before running the application.

### 5. Run the application

```bash
uvicorn app.main:app --reload
```

Open the interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## Running Tests

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

The current test suite contains **19 passing tests** covering product operations, order processing, inventory management, caching, idempotency, order status transitions, and authentication.

## Core Engineering Focus

The primary engineering focus of StockFlow is maintaining inventory consistency during concurrent order requests.

Database transactions and row-level locking help ensure that two simultaneous orders cannot both successfully reserve the same last available unit.

## Future Improvements

- Database migration management.
- Deployment and production configuration.
- More extensive concurrency and integration testing.
- Improved monitoring and logging.