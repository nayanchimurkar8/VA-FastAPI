# from fastapi import FastAPI
# from pydantic import BaseModel
# from pymongo import MongoClient
# from bson import ObjectId

# app = FastAPI()

# # Connect to MongoDB
# client = MongoClient("mongodb://127.0.0.1:27017")

# # Select database
# db = client["student_db"]

# # Select Collection
# students_collection=db["students"]

# # Pydantic model for student data
# class Student(BaseModel):
#     name: str
#     email: str
#     course: str

# @app.get("/")
# def home():
#     return {"message": "FastAPI is working!"}

# @app.get("/health")
# def health():
#     try:
#         client.admin.command("ping")
#         return {"message": "MongoDB connected successfully"}
#     except Exception as e:
#         return {"message ": "MongoDB connection failed", "error": str(e)}

# # CREATED POST API
# @app.post("/students")
# def add_student(student: Student):
#     student_data = student.model_dump()
#     result = students_collection.insert_one(student_data)
#     return {
#         "message": "Student added successfully",
#         "student_id": str(result.inserted_id)
#     }

# @app.get("/students")
# def get_students():
#     students = students_collection.find()  # Get all students

#     result = []  # Create an empty list

#     # Read each student
#     for student in students:
#         result.append(format_student(student))
#     return result  # Return all students

# # Format student data
# def format_student(student):
#     return {
#         "id": str(student["_id"]),
#         "name": student["name"],
#         "email": student["email"],
#         "course": student["course"]
#     }


from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from pymongo import MongoClient
from bson import ObjectId
from bson.errors import InvalidId

app = FastAPI()

# Connect to MongoDB
client = MongoClient("mongodb://127.0.0.1:27017")

# Select database
db = client["student_db"]

# Select collection
students_collection = db["students"]


# Pydantic model for student data
class Student(BaseModel):
    name: str
    email: str
    course: str


# Home API
@app.get("/")
def home():
    return {"message": "FastAPI is working!"}


# Check MongoDB connection
@app.get("/health")
def health():
    try:
        client.admin.command("ping")
        return {"message": "MongoDB connected successfully"}
    except Exception as e:
        return {
            "message": "MongoDB connection failed",
            "error": str(e)
        }


# Format MongoDB student data
def format_student(student):
    return {
        "id": str(student["_id"]),
        "name": student["name"],
        "email": student["email"],
        "course": student["course"]
    }


# CREATE API - Add a student
@app.post("/students")
def add_student(student: Student):
    student_data = student.model_dump()

    result = students_collection.insert_one(student_data)

    return {
        "message": "Student added successfully",
        "student_id": str(result.inserted_id)
    }


# READ API - Get all students
@app.get("/students")
def get_students():
    students = students_collection.find()

    result = []

    for student in students:
        result.append(format_student(student))

    return result


# READ API - Get one student by ID
@app.get("/students/{student_id}")
def get_student(student_id: str):
    try:
        id = ObjectId(student_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid student ID")

    student = students_collection.find_one({"_id": id})

    if student:
        return format_student(student)

    raise HTTPException(status_code=404, detail="Student not found")


# UPDATE API - Update student details
@app.put("/students/{student_id}")
def update_student(student_id: str, student: Student):
    try:
        id = ObjectId(student_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid student ID")

    data = student.model_dump()

    result = students_collection.update_one(
        {"_id": id},
        {"$set": data}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Student not found")

    return {"message": "Student updated successfully"}


# DELETE API - Delete a student
@app.delete("/students/{student_id}")
def delete_student(student_id: str):
    try:
        id = ObjectId(student_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid student ID")

    result = students_collection.delete_one({"_id": id})

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Student not found")

    return {"message": "Student deleted successfully"}
