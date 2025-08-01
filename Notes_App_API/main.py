from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
from typing import Optional

app = FastAPI()

NOTES_DIR = "notes"
os.makedirs(NOTES_DIR, exist_ok=True)

class Note(BaseModel):
    title: str
    content: str

class NoteUpdate(BaseModel):
    content: str

@app.post("/notes/", status_code=201)
async def create_note(note: Note):
    try:
        # Sanitize filename
        safe_title = "".join(c for c in note.title if c.isalnum() or c in " _-").strip()
        if not safe_title:
            raise HTTPException(status_code=400, detail="Invalid note title")
        
        file_path = os.path.join(NOTES_DIR, f"{safe_title}.txt")
        if os.path.exists(file_path):
            raise HTTPException(status_code=400, detail="Note with this title already exists")
        with open(file_path, "w") as file:
            file.write(note.content)
        
        return {"message": "Note created successfully", "title": safe_title}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating note: {str(e)}")

@app.get("/notes/{title}")
async def read_note(title: str):
    try:
        safe_title = "".join(c for c in title if c.isalnum() or c in " _-").strip()
        file_path = os.path.join(NOTES_DIR, f"{safe_title}.txt")
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Note not found")
        
        with open(file_path, "r") as file:
            content = file.read()
        
        return {"title": safe_title, "content": content}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading note: {str(e)}")

@app.put("/notes/{title}")
async def update_note(title: str, note_update: NoteUpdate):
    try:
        safe_title = "".join(c for c in title if c.isalnum() or c in " _-").strip()
        file_path = os.path.join(NOTES_DIR, f"{safe_title}.txt")
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Note not found")
        
        with open(file_path, "w") as file:
            file.write(note_update.content)
        
        return {"message": "Note updated successfully", "title": safe_title}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error updating note: {str(e)}")

@app.delete("/notes/{title}")
async def delete_note(title: str):
    try:
        safe_title = "".join(c for c in title if c.isalnum() or c in " _-").strip()
        file_path = os.path.join(NOTES_DIR, f"{safe_title}.txt")
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="Note not found")
        
        os.remove(file_path)
        return {"message": "Note deleted successfully", "title": safe_title}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting note: {str(e)}")

@app.get("/notes/")
async def list_notes():
    try:
        notes = []
        for filename in os.listdir(NOTES_DIR):
            if filename.endswith(".txt"):
                title = filename[:-4] 
                notes.append({"title": title})
        return {"notes": notes}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing notes: {str(e)}")