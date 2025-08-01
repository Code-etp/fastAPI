from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, List, Optional
import json
import os
from fastapi.encoders import jsonable_encoder

app = FastAPI()


class SubjectScores(BaseModel):
    math: float
    science: float
    english: float
    history: float

class Student(BaseModel):
    name: str
    subject_scores: SubjectScores
    average: Optional[float] = None
    grade: Optional[str] = None


DATA_FILE = "students.json"

def calculate_average(scores: SubjectScores) -> float:
    return (scores.math + scores.science + scores.english + scores.history) / 4

def calculate_grade(average: float) -> str:
    if average >= 90:
        return "A"
    elif average >= 80:
        return "B"
    elif average >= 70:
        return "C"
    elif average >= 60:
        return "D"
    else:
        return "F"

def load_students() -> Dict[str, Student]:
    try:
        if not os.path.exists(DATA_FILE):
            return {}
        
        with open(DATA_FILE, "r") as file:
            data = json.load(file)
            return {name: Student(**student) for name, student in data.items()}
    except Exception as e:
        print(f"Error loading students: {e}")
        return {}

def save_students(students: Dict[str, Student]):
    try:
        with open(DATA_FILE, "w") as file:
            json.dump(jsonable_encoder(students), file, indent=4)
    except Exception as e:
        print(f"Error saving students: {e}")

@app.post("/students/", response_model=Student)
async def create_student(student: Student):
    try:
        students = load_students()
        
        if student.name in students:
            raise HTTPException(status_code=400, detail="Student already exists")
        
        student.average = calculate_average(student.subject_scores)
        student.grade = calculate_grade(student.average)
        
        students[student.name] = student
        save_students(students)
        
        return student
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating student: {str(e)}")

@app.get("/students/{name}", response_model=Student)
async def get_student(name: str):
    try:
        students = load_students()
        
        if name not in students:
            raise HTTPException(status_code=404, detail="Student not found")
            
        return students[name]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving student: {str(e)}")

@app.get("/students/", response_model=List[Student])
async def get_all_students():
    try:
        students = load_students()
        return list(students.values())
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving students: {str(e)}")