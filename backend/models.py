from sqlalchemy import Boolean, Float, ForeignKey, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from .database import Base

class Student(Base):
    __tablename__ = "students"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    created_at: Mapped[str] = mapped_column(String(40))
    records: Mapped[list["AcademicRecord"]] = relationship(back_populates="student", cascade="all, delete-orphan")
    display_number: Mapped["StudentNumber | None"] = relationship(lazy="joined")

class StudentNumber(Base):
    __tablename__ = "student_numbers"
    __table_args__ = {"sqlite_autoincrement": True}
    number: Mapped[int] = mapped_column(Integer, primary_key=True)
    student_id: Mapped[str] = mapped_column(
        ForeignKey("students.id", ondelete="CASCADE"), unique=True
    )

class AcademicRecord(Base):
    __tablename__ = "academic_records"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    student_id: Mapped[str] = mapped_column(ForeignKey("students.id"), index=True)
    student: Mapped[Student] = relationship(back_populates="records")
    inputs: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[str] = mapped_column(String(40))
    predictions: Mapped[list["Prediction"]] = relationship(cascade="all, delete-orphan")

class Prediction(Base):
    __tablename__ = "predictions"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    record_id: Mapped[str] = mapped_column(ForeignKey("academic_records.id"), index=True)
    record: Mapped[AcademicRecord] = relationship(overlaps="predictions")
    score: Mapped[float] = mapped_column(Float)
    category: Mapped[str] = mapped_column(String(40), index=True)
    timestamp: Mapped[str] = mapped_column(String(40), index=True)
    demo: Mapped[bool] = mapped_column(Boolean, index=True)
    result: Mapped[dict] = mapped_column(JSON)
    recommendations: Mapped[list["Recommendation"]] = relationship(cascade="all, delete-orphan")

class Recommendation(Base):
    __tablename__ = "recommendations"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    prediction_id: Mapped[str] = mapped_column(ForeignKey("predictions.id"), index=True)
    category: Mapped[str] = mapped_column(String(50))
    text: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[str] = mapped_column(String(40))
