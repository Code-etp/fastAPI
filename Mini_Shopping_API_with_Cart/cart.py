import json
import math
from typing import Dict, List
from fastapi.encoders import jsonable_encoder

class Cart:
    def __init__(self):
        self.items = {}
        self.file_path = "cart.json"
    
    def load_cart(self) -> Dict:
        try:
            with open(self.file_path, "r") as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def save_cart(self, cart_data: Dict):
        with open(self.file_path, "w") as file:
            json.dump(jsonable_encoder(cart_data), file, indent=4)
    
    def add_item(self, product_id: int, quantity: int) -> Dict:
        cart_data = self.load_cart()
        
        if product_id in cart_data:
            cart_data[product_id] += quantity
        else:
            cart_data[product_id] = quantity
        
        self.save_cart(cart_data)
        return cart_data
    
    def calculate_total(self, products: List[Dict]) -> Dict:
        cart_data = self.load_cart()
        total = 0.0
        items = []
        
        for product_id, quantity in cart_data.items():
            product = next((p for p in products if p["id"] == product_id), None)
            if product:
                item_total = math.ceil(product["price"] * quantity * 100) / 100  
                items.append({
                    "product": product,
                    "quantity": quantity,
                    "item_total": item_total
                })
                total += item_total
        
        return {
            "items": items,
            "total": math.ceil(total * 100) / 100  
        }