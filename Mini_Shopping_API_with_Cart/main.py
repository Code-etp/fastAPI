from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import json
import os
from cart import Cart

app = FastAPI()
cart_handler = Cart()


class Product(BaseModel):
    id: int
    name: str
    price: float


PRODUCTS_FILE = "products.json"

def load_products() -> List[Product]:
    try:
        if not os.path.exists(PRODUCTS_FILE):
            
            sample_products = [
                {"id": 1, "name": "Laptop", "price": 10000},
                {"id": 2, "name": "Smartphone", "price": 700},
                {"id": 3, "name": "Headphones", "price": 600},
                {"id": 4, "name": "Mouse", "price": 6000},
                {"id": 5, "name": "Desktop", "price": 988}
                
                
            ]
            with open(PRODUCTS_FILE, "w") as file:
                json.dump(sample_products, file, indent=4)
            return sample_products
        
        with open(PRODUCTS_FILE, "r") as file:
            return json.load(file)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading products: {str(e)}")

@app.get("/products/", response_model=List[Product])
async def get_products():
    try:
        return load_products()
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/cart/add/")
async def add_to_cart(product_id: int, qty: int = 1):
    try:
        products = load_products()
        if not any(p["id"] == product_id for p in products):
            raise HTTPException(status_code=404, detail="Product not found")
        
        if qty <= 0:
            raise HTTPException(status_code=400, detail="Quantity must be positive")
        
        cart_handler.add_item(product_id, qty)
        return {"message": "Product added to cart", "product_id": product_id, "quantity": qty}
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/cart/checkout/")
async def checkout():
    try:
        products = load_products()
        cart_summary = cart_handler.calculate_total(products)
        
        if not cart_summary["items"]:
            raise HTTPException(status_code=400, detail="Cart is empty")
        
        return cart_summary
    except HTTPException as he:
        raise he
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))