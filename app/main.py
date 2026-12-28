from fastapi import FastAPI
from app.routers import products

app = FastAPI(
    title="StockFlow API",
    description="Reliable Order Processing & Inventory Platform",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "Welcome to StockFlow API"}


app.include_router(products.router)