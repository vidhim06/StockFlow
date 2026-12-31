from fastapi import FastAPI
from app.routers import products

from app.routers import orders

from app.routers import auth

app = FastAPI(
    title="StockFlow API",
    description="Reliable Order Processing & Inventory Platform",
    version="1.0.0"
)


app.include_router(orders.router)
app.include_router(auth.router)

@app.get("/")
def home():
    return {"message": "Welcome to StockFlow API"}


app.include_router(products.router)