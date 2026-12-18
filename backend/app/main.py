from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from .database import create_tables_and_db, get_session
from .models import Exam, CreateExam, UpdateExam, Subject, CreateSubject, UpdateSubject
from fastapi import Depends
from sqlmodel import Session, select, func

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables_and_db()
    yield
app = FastAPI(lifespan=lifespan)

@app.post("/subjects", response_model=Subject, status_code=201)
def create_subject(data: CreateSubject, session: Session = Depends(get_session)):
    name = data.name.strip()
    if not name:
        raise HTTPException(status_code=422, detail="this field cannot be empty")

    statement = select(Subject).where(func.lower(Subject.name) == name.lower())
    existing = session.exec(statement).first()

    if existing:
        raise HTTPException(status_code=409, detail="name already exists")

    subject = Subject(name=name)
    session.add(subject)
    session.commit()
    session.refresh(subject)
    return subject

@app.get("/subjects", response_model=list[Subject])
def list_subjects(session: Session = Depends(get_session)):
    subjects = session.exec(select(Subject)).all()
    return subjects

@app.get("/subjects/{subject_id}", response_model=Subject)
def get_subject(subject_id: int, session: Session = Depends(get_session)):
    subject = session.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    return subject

@app.patch("/subjects/{subject_id}", response_model=Subject)
def update_subject(subject_id: int, data: UpdateSubject, session: Session = Depends(get_session)):
    subject = session.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    changes = data.model_dump(exclude_unset=True)
    if "name" in changes:
        name = changes["name"].strip()
        if not name:
            raise HTTPException(status_code=422, detail="this field cannot be empty")

        statement = select(Subject).where(
            func.lower(Subject.name) == name.lower(),
            Subject.id != subject_id,
        )
        if session.exec(statement).first():
            raise HTTPException(status_code=409, detail="name already exists")
        
        changes["name"] = name

    for key, value in changes.items():
        setattr(subject, key, value)

    session.add(subject)
    session.commit()
    session.refresh(subject)
    return subject

@app.delete("/subjects/{subject_id}", response_model=None, status_code=204)
def delete_subject(subject_id: int, session: Session = Depends(get_session)):
    subject = session.get(Subject, subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")

    if subject.exams or subject.topics:
        raise HTTPException(status_code=409, detail="Subject not empty")

    session.delete(subject)
    session.commit()

@app.post("/exams", response_model=Exam, status_code=201)
def create_exam(data: CreateExam, session: Session = Depends(get_session)):
    subject = session.get(Subject, data.subject_id)
    if subject is None:
        raise HTTPException(status_code=404, detail="Subject not found")
    
    exam = Exam.model_validate(data)
    session.add(exam)
    session.commit()
    session.refresh(exam)
    return exam

@app.get("/exams", response_model=list[Exam])
def list_exams(session: Session = Depends(get_session)):
    exams = session.exec(select(Exam)).all()
    return exams

@app.get("/exams/{exam_id}", response_model=Exam)
def get_exam(exam_id: int, session: Session = Depends(get_session)):
    exam = session.get(Exam, exam_id)
    if exam is None:
        raise HTTPException(status_code=404, detail="Exam not found")
    return exam

@app.patch("/exams/{exam_id}", response_model=Exam)
def update_exam(exam_id: int, data: UpdateExam, session: Session = Depends(get_session)):
    exam = session.get(Exam, exam_id)
    if exam is None:
        raise HTTPException(status_code=404, detail="Exam not found")

    changes = data.model_dump(exclude_unset=True)
    for key, value in changes.items():
        setattr(exam, key, value)

    session.add(exam)
    session.commit()
    session.refresh(exam)

    return exam

@app.delete("/exams/{exam_id}", response_model=None, status_code=204)
def delete_exam(exam_id: int, session: Session = Depends(get_session)):
    exam = session.get(Exam, exam_id)
    if exam is None:
        raise HTTPException(status_code=404, detail="Exam not found")

    for exam_topic in exam.syllabus:
        session.delete(exam_topic)

    session.delete(exam)
    session.commit()