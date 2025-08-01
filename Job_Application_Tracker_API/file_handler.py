import json
from typing import List, Dict
from fastapi.encoders import jsonable_encoder

class FileHandler:
    def __init__(self, filename: str):
        self.filename = filename
    
    def read_data(self) -> List[Dict]:
        try:
            with open(self.filename, 'r') as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def write_data(self, data: List[Dict]):
        with open(self.filename, 'w') as file:
            json.dump(jsonable_encoder(data), file, indent=4)
    
    def search_data(self, status: str = None) -> List[Dict]:
        data = self.read_data()
        if status:
            return [app for app in data if app['status'].lower() == status.lower()]
        return data