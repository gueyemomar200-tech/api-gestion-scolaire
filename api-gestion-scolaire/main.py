from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict
from statistics import mean

app = FastAPI(title="School Management API")

# ==============================
# Models (Schemas)
# ==============================

class StudentCreate(BaseModel):
    name: str
    age: int


class StudentUpdate(BaseModel):
    name: str
    age: int


class Grade(BaseModel):
    value: float


class ClassroomCreate(BaseModel):
    name: str


# ==============================
# In-memory storage
# ==============================

students: Dict[int, dict] = {}
classes: Dict[int, dict] = {}

student_id_counter = 1
class_id_counter = 1


# ==============================
# CLASSROOM ROUTES
# ==============================

@app.post("/classes")
def create_class(classroom: ClassroomCreate):
    global class_id_counter

    # Prevent duplicate class names
    for c in classes.values():
        if c["name"].lower() == classroom.name.lower():
            raise HTTPException(status_code=400, detail="Class already exists")

    new_class = {
        "id": class_id_counter,
        "name": classroom.name,
        "students": []
    }

    classes[class_id_counter] = new_class
    class_id_counter += 1

    return new_class


@app.get("/classes")
def get_all_classes():
    return list(classes.values())


@app.get("/classes/{class_id}")
def get_class_details(class_id: int):
    if class_id not in classes:
        raise HTTPException(status_code=404, detail="Class not found")

    classroom = classes[class_id]

    detailed_students = [students[s_id] for s_id in classroom["students"]]

    return {
        "id": classroom["id"],
        "name": classroom["name"],
        "number_of_students": len(classroom["students"]),
        "students": detailed_students
    }


@app.delete("/classes/{class_id}")
def delete_class(class_id: int):
    if class_id not in classes:
        raise HTTPException(status_code=404, detail="Class not found")

    del classes[class_id]
    return {"message": "Class deleted successfully"}


# ==============================
# STUDENT ROUTES
# ==============================

@app.post("/students")
def create_student(student: StudentCreate):
    global student_id_counter

    new_student = {
        "id": student_id_counter,
        "name": student.name,
        "age": student.age,
        "grades": []
    }

    students[student_id_counter] = new_student
    student_id_counter += 1

    return new_student


@app.get("/students/{student_id}")
def get_student(student_id: int):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    return students[student_id]


@app.put("/students/{student_id}")
def update_student(student_id: int, updated_student: StudentUpdate):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    students[student_id]["name"] = updated_student.name
    students[student_id]["age"] = updated_student.age

    return students[student_id]


@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    # Remove student from all classes
    for classroom in classes.values():
        if student_id in classroom["students"]:
            classroom["students"].remove(student_id)

    del students[student_id]

    return {"message": "Student deleted successfully"}


# ==============================
# LINK STUDENT TO CLASS
# ==============================

@app.post("/classes/{class_id}/students/{student_id}")
def add_student_to_class(class_id: int, student_id: int):
    if class_id not in classes:
        raise HTTPException(status_code=404, detail="Class not found")

    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    if student_id in classes[class_id]["students"]:
        raise HTTPException(status_code=400, detail="Student already in class")

    classes[class_id]["students"].append(student_id)

    return {"message": "Student added to class successfully"}


@app.delete("/classes/{class_id}/students/{student_id}")
def remove_student_from_class(class_id: int, student_id: int):
    if class_id not in classes:
        raise HTTPException(status_code=404, detail="Class not found")

    if student_id not in classes[class_id]["students"]:
        raise HTTPException(status_code=404, detail="Student not in class")

    classes[class_id]["students"].remove(student_id)

    return {"message": "Student removed from class successfully"}


@app.get("/classes/{class_id}/students")
def get_students_in_class(class_id: int):
    if class_id not in classes:
        raise HTTPException(status_code=404, detail="Class not found")

    return [students[s_id] for s_id in classes[class_id]["students"]]


# ==============================
# GRADES MANAGEMENT (BONUS)
# ==============================

@app.post("/students/{student_id}/grades")
def add_grade(student_id: int, grade: Grade):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    students[student_id]["grades"].append(grade.value)

    return {"message": "Grade added successfully"}


@app.get("/students/{student_id}/average")
def calculate_student_average(student_id: int):
    if student_id not in students:
        raise HTTPException(status_code=404, detail="Student not found")

    grades = students[student_id]["grades"]

    if not grades:
        return {"average": 0}

    return {"average": round(mean(grades), 2)}


@app.get("/classes/{class_id}/average")
def calculate_class_average(class_id: int):
    if class_id not in classes:
        raise HTTPException(status_code=404, detail="Class not found")

    all_grades = []

    for student_id in classes[class_id]["students"]:
        all_grades.extend(students[student_id]["grades"])

    if not all_grades:
        return {"class_average": 0}

    return {"class_average": round(mean(all_grades), 2)}


# ==============================
# STATISTICS (BONUS)
# ==============================

@app.get("/stats")
def get_statistics():
    return {
        "total_classes": len(classes),
        "total_students": len(students)
    }
