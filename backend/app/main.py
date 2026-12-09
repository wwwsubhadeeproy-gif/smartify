from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from .database import create_tables_and_db, get_session
from .models import Exam, CreateExam
from fastapi import Depends
from sqlmodel import Session, select

@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables_and_db()
    yield
app = FastAPI(lifespan=lifespan)

@app.post("/exams", response_model=Exam, status_code=201)
def create_exam(data: CreateExam, session: Session = Depends(get_session)):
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
        raise HTTPException(status_code=404, detail="Exam Not Found")
    return exam