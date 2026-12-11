from enum import Enum
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Student Record & Grade API")


class Grade(str, Enum):
    A = "Grade A"
    B = "Grade B"
    C = "Grade C"
    D = "Grade D"
    E = "Grade E"


class StudentCreate(BaseModel):
    name: str = Field(..., min_length=1, description="Student full name")
    marks: float = Field(..., ge=0.0, le=100.0, description="Marks between 0 and 100")


class StudentRecord(BaseModel):
    id: int
    name: str
    marks: float
    grade: Grade


class ClassAverageResponse(BaseModel):
    total_students: int
    overall_average: float | None
    average_by_grade: dict[str, float | None]


def calculate_grade(marks: float) -> Grade:
    if marks >= 90:
        return Grade.A
    if marks >= 80:
        return Grade.B
    if marks >= 70:
        return Grade.C
    if marks >= 60:
        return Grade.D
    return Grade.E


students_db: list[StudentRecord] = []
next_student_id: int = 1


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "Student Record & Grade API is running"}


@app.post("/students", response_model=StudentRecord, status_code=201)
def add_student(payload: StudentCreate) -> StudentRecord:
    global next_student_id

    clean_name = payload.name.strip()
    if not clean_name:
        raise HTTPException(status_code=400, detail="Student name cannot be blank.")

    record = StudentRecord(
        id=next_student_id,
        name=clean_name,
        marks=round(payload.marks, 2),
        grade=calculate_grade(payload.marks),
    )
    students_db.append(record)
    next_student_id += 1
    return record


@app.get("/students", response_model=list[StudentRecord])
def list_students(grade: Grade | None = Query(default=None, description="Filter by grade")) -> list[StudentRecord]:
    if grade is None:
        return students_db
    return [student for student in students_db if student.grade == grade]


@app.get("/students/average", response_model=ClassAverageResponse)
def get_class_average() -> ClassAverageResponse:
    if not students_db:
        return ClassAverageResponse(
            total_students=0,
            overall_average=None,
            average_by_grade={g.value: None for g in Grade},
        )

    overall_avg = round(sum(s.marks for s in students_db) / len(students_db), 2)

    by_grade: dict[str, float | None] = {}
    for g in Grade:
        matching = [s.marks for s in students_db if s.grade == g]
        by_grade[g.value] = round(sum(matching) / len(matching), 2) if matching else None

    return ClassAverageResponse(
        total_students=len(students_db),
        overall_average=overall_avg,
        average_by_grade=by_grade,
    )


@app.get("/students/{student_id}", response_model=StudentRecord)
def get_student(student_id: int) -> StudentRecord:
    for student in students_db:
        if student.id == student_id:
            return student
    raise HTTPException(status_code=404, detail=f"Student with id {student_id} not found.")


@app.delete("/students/{student_id}")
def delete_student(student_id: int) -> dict[str, str]:
    for idx, student in enumerate(students_db):
        if student.id == student_id:
            removed = students_db.pop(idx)
            return {"message": f"Deleted student '{removed.name}' (ID {removed.id})."}
    raise HTTPException(status_code=404, detail=f"Student with id {student_id} not found.")