from datetime import date
from sqlmodel import SQLModel, Field, Relationship
from typing import List, Optional
from enum import Enum
from pydantic import field_validator

class SubjectBase(SQLModel):
    name: str = Field(unique=True)

class CreateSubject(SubjectBase):
    pass

class UpdateSubject(SQLModel):
    name: Optional[str] = None
    @field_validator("name")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("this field cannot be null")
        return value

class Subject(SubjectBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    exams: List["Exam"] = Relationship(back_populates="subject")
    topics: List["Topic"] = Relationship(back_populates="subject")

class ExamBase(SQLModel):
    name: str
    exam_date: date
    subject_id: int = Field(foreign_key="subject.id")

class CreateExam(ExamBase):
    pass

class UpdateExam(SQLModel):
    name: Optional[str] = None
    exam_date: Optional[date] = None

    @field_validator("name", "exam_date")
    @classmethod
    def reject_null(cls, value):
        if value is None:
            raise ValueError("this field cannot be null")
        return value

class Exam(ExamBase, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    subject: Optional[Subject] = Relationship(back_populates="exams")
    syllabus: List["ExamTopic"] = Relationship(back_populates="exam")

class Topic(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    subject_id: int = Field(foreign_key="subject.id")
    name: str
    difficulty: int                 # ranges from 1 (easy) to 5 (hard)
    confidence: int = 0             # ranging from 0 (clueless) to 10 (mastered)
    est_hours: float = 2.0          # estimated time in hrs to prepare
    revisions: int = 0              # no.of revisions, always updated together with last_revised
    last_revised: Optional[date] = None   # set by the revise action, not edited directly
    subject: Optional[Subject] = Relationship(back_populates="topics")
    exam_links: List["ExamTopic"] = Relationship(back_populates="topic")
    materials: List["Material"] = Relationship(back_populates="topic")
    
class ExamTopic(SQLModel, table=True):
    exam_id: int = Field(foreign_key="exam.id", primary_key=True)
    topic_id: int = Field(foreign_key="topic.id", primary_key=True)
    weight: Optional[float] = None             # share of marks ranging from 0 to 1
    archived: bool = False         # if True, deleted from syllabus

    exam: Optional[Exam] = Relationship(back_populates="syllabus")
    topic: Optional[Topic] = Relationship(back_populates="exam_links")

class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    due_date: date
    priority: int = 1               # ranges from 1 (low) to 3 (high)
    finished: bool = False

class MaterialType(str, Enum):
    NOTES = "notes"
    PDF = "pdf"
    PPT = "ppt"
    BOOK = "book"
    LINK = "link"
    SYLLABUS = "syllabus"

class Material(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    type: MaterialType
    source: str                      # file path under uploads/, or a URL
    topic_id: Optional[int] = Field(default=None, foreign_key="topic.id")
    indexed: bool = False            # has RAG chunked and embedded it yet?

    topic: Optional["Topic"] = Relationship(back_populates="materials")

