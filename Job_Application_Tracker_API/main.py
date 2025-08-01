from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
from typing import List, Optional
from file_handler import FileHandler

app = FastAPI()
file_handler = FileHandler("applications.json")

# Job Application model
class JobApplication(BaseModel):
    name: str
    company: str
    position: str
    status: str 

@app.post("/applications/", response_model=JobApplication)
async def create_application(application: JobApplication):
    try:
        valid_statuses = ["pending", "interview", "rejected", "accepted"]
        if application.status.lower() not in valid_statuses:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
            )
        applications = file_handler.read_data()
        applications.append(application.dict())
        file_handler.write_data(applications)
        
        return application
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/applications/", response_model=List[JobApplication])
async def get_applications():
    try:
        return file_handler.read_data()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/applications/search/", response_model=List[JobApplication])
async def search_applications(status: Optional[str] = Query(None)):
    try:
        if status:
            valid_statuses = ["pending", "interview", "rejected", "accepted"]
            if status.lower() not in valid_statuses:
                raise HTTPException(
                    status_code=400,
                    detail=f"Invalid status. Must be one of: {', '.join(valid_statuses)}"
                )
        return file_handler.search_data(status)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))