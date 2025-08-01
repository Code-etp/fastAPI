from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import Dict, List, Optional

app = FastAPI()

contacts_db: Dict[str, Dict] = {}

class Contact(BaseModel):
    name: str
    phone: str
    email: str

class ContactUpdate(BaseModel):
    phone: Optional[str] = None
    email: Optional[str] = None

@app.post("/contacts/", status_code=201)
async def create_contact(contact: Contact):
    try:

        if not contact.name.strip():
            raise HTTPException(status_code=400, detail="Name cannot be empty")
        
        if contact.name.lower() in (name.lower() for name in contacts_db.keys()):
            raise HTTPException(status_code=400, detail="Contact already exists")
        
        if not contact.phone.strip().isdigit():
            raise HTTPException(status_code=400, detail="Phone number should contain only digits")
        
        if "@" not in contact.email or "." not in contact.email:
            raise HTTPException(status_code=400, detail="Invalid email format")
        
        contacts_db[contact.name] = {
            "phone": contact.phone,
            "email": contact.email
        }
        
        return {"message": "Contact created successfully", "contact": contact.dict()}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating contact: {str(e)}")

@app.get("/contacts/", response_model=List[Contact])
async def get_contacts(name: Optional[str] = Query(None)):
    try:
        if name:
            matching_contacts = [
                Contact(name=contact_name, phone=details["phone"], email=details["email"])
                for contact_name, details in contacts_db.items()
                if name.lower() in contact_name.lower()
            ]
            if not matching_contacts:
                raise HTTPException(status_code=404, detail="No contacts found")
            return matching_contacts
        else:
            return [
                Contact(name=name, phone=details["phone"], email=details["email"])
                for name, details in contacts_db.items()
            ]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving contacts: {str(e)}")

@app.get("/contacts/{name}", response_model=Contact)
async def get_contact_by_name(name: str):
    try:
        contact_name = next(
            (key for key in contacts_db.keys() if key.lower() == name.lower()),
            None
        )
        
        if not contact_name:
            raise HTTPException(status_code=404, detail="Contact not found")
        
        contact_data = contacts_db[contact_name]
        return Contact(name=contact_name, phone=contact_data["phone"], email=contact_data["email"])
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving contact: {str(e)}")

@app.put("/contacts/{name}")
async def update_contact(name: str, contact_update: ContactUpdate):
    try:
        contact_name = next(
            (key for key in contacts_db.keys() if key.lower() == name.lower()),
            None
        )
        
        if not contact_name:
            raise HTTPException(status_code=404, detail="Contact not found")
        
        if contact_update.phone is not None:
            if not contact_update.phone.strip().isdigit():
                raise HTTPException(status_code=400, detail="Phone number should contain only digits")
            contacts_db[contact_name]["phone"] = contact_update.phone
        
        if contact_update.email is not None:
            if "@" not in contact_update.email or "." not in contact_update.email:
                raise HTTPException(status_code=400, detail="Invalid email format")
            contacts_db[contact_name]["email"] = contact_update.email
        
        return {
            "message": "Contact updated successfully",
            "contact": Contact(
                name=contact_name,
                phone=contacts_db[contact_name]["phone"],
                email=contacts_db[contact_name]["email"]
            ).dict()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating contact: {str(e)}")

@app.delete("/contacts/{name}")
async def delete_contact(name: str):
    try:
        contact_name = next(
            (key for key in contacts_db.keys() if key.lower() == name.lower()),
            None
        )
        
        if not contact_name:
            raise HTTPException(status_code=404, detail="Contact not found")
        
        del contacts_db[contact_name]
        return {"message": "Contact deleted successfully", "name": contact_name}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting contact: {str(e)}")