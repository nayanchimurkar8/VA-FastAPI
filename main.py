
from fastapi import FastAPI, HTTPException
import mysql.connector
from pydantic import BaseModel


# Create FastAPI application
app = FastAPI()


# Pydantic model for student data
class Student(BaseModel):
    name: str
    email: str
    course: str
# Pydantic model for updating selected student fields
class StudentUpdate(BaseModel):
    name: str | None = None
    email: str | None = None
    course: str | None = None


# Function to connect to MySQL database
def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="nayan@2004",
        database="student_db"
    )
    return connection


# 1. HOME API
@app.get("/")
def home():
    return {
        "message": "Welcome to FastAPI"
    }


# 2. HEALTH CHECK API
@app.get("/health")
def health_check():
    try:
        connection = get_db_connection()

        if connection.is_connected():
            connection.close()
            return {
                "status": "success",
                "message": "MySQL connected successfully"
            }

        connection.close()
        return {
            "status": "error",
            "message": "MySQL connection failed"
        }

    except mysql.connector.Error as error:
        return {
            "status": "error",
            "message": str(error)
        }


# 3. CREATE STUDENT (INSERT)
@app.post("/students", status_code=201)
def create_student(student: Student):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        INSERT INTO students (name, email, course)
        VALUES (%s, %s, %s)
    """

    values = (
        student.name,
        student.email,
        student.course
    )

    cursor.execute(query, values)

    connection.commit()

    student_id = cursor.lastrowid

    cursor.close()
    connection.close()

    return {
        "message": "Student created successfully",
        "student_id": student_id
    }


# 4. GET ALL STUDENTS (SELECT)
@app.get("/students")
def get_students():

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students"

    cursor.execute(query)

    students = cursor.fetchall()

    cursor.close()
    connection.close()

    return {
        "students": students
    }


# 5. GET SINGLE STUDENT BY ID
@app.get("/students/{student_id}")
def get_student(student_id: int):

    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students WHERE id = %s"

    # A comma makes this a single-element tuple
    cursor.execute(query, (student_id,))

    student = cursor.fetchone()

    cursor.close()
    connection.close()

    if student is None:
        return {
            "status": "error",
            "message": "Student not found"
        }

    return student


# 6. UPDATE STUDENT
@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
        UPDATE students
        SET name = %s, email = %s, course = %s
        WHERE id = %s
    """

    values = (
        student.name,
        student.email,
        student.course,
        student_id
    )

    cursor.execute(query, values)

    connection.commit()

    updated_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if updated_rows == 0:
        return {
            "status": "error",
            "message": "Student not found or no changes made"
        }

    return {
        "message": "Student updated successfully"
    }


@app.patch("/students/{student_id}")
def patch_student(student_id: int, student: StudentUpdate):

    connection = get_db_connection()
    cursor = connection.cursor()

    # Check whether the student exists
    cursor.execute(
        "SELECT * FROM students WHERE id = %s",
        (student_id,)
    )

    existing_student = cursor.fetchone()

    if existing_student is None:
        cursor.close()
        connection.close()

        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    # Update name if provided
    if student.name is not None:
        cursor.execute(
            "UPDATE students SET name = %s WHERE id = %s",
            (student.name, student_id)
        )

    # Update email if provided
    if student.email is not None:
        cursor.execute(
            "UPDATE students SET email = %s WHERE id = %s",
            (student.email, student_id)
        )

    # Update course if provided
    if student.course is not None:
        cursor.execute(
            "UPDATE students SET course = %s WHERE id = %s",
            (student.course, student_id)
        )

    connection.commit()

    cursor.close()
    connection.close()

    return {
        "message": "Student details updated successfully"
    }

# 8. DELETE STUDENT
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    connection = get_db_connection()
    cursor = connection.cursor()

    query = "DELETE FROM students WHERE id = %s"

    cursor.execute(query, (student_id,))

    connection.commit()

    deleted_rows = cursor.rowcount

    cursor.close()
    connection.close()

    if deleted_rows == 0:
        return {
            "status": "error",
            "message": "Student not found"
        }

    return {
        "message": "Student deleted successfully"
    }
