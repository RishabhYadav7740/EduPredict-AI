from typing import Literal
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import delete, exists, select
from backend.config import public_demo
from backend.database import session
from backend.models import AcademicRecord, Prediction, Recommendation, Student
from backend.schemas import Filters
from backend.services.analytics_service import rows
from backend.services.student_numbers import prediction_result

router = APIRouter(tags=["History"])

@router.get("/students")
def students(offset: int=Query(0,ge=0), limit: int=Query(25,ge=1,le=100), db=Depends(session)):
    stmt = select(Student).order_by(Student.created_at.desc(), Student.id).offset(offset).limit(limit)
    return [{"id":r.id,"student_number":r.display_number.number,"created_at":r.created_at} for r in db.scalars(stmt)]

@router.get("/students/{student_id}")
def student(student_id: UUID, db=Depends(session)):
    record = db.get(Student,str(student_id))
    if not record:
        raise HTTPException(404,"Student not found.")
    return dict(id=record.id,student_number=record.display_number.number,created_at=record.created_at,
                predictions=[prediction_result(p) for x in record.records for p in x.predictions])

@router.get("/predictions")
def predictions(filters: Filters=Depends(), page: int=Query(1,ge=1), size: int=Query(15,ge=1,le=100),
                sort: Literal["newest","oldest","highest","lowest"]="newest", db=Depends(session)):
    records = list(rows(db,filters,sort))
    return dict(items=records[(page-1)*size:page*size],total=len(records),page=page)

@router.delete("/demo")
def clear_demo(confirm: Literal["demo"], db=Depends(session)):
    if public_demo:
        raise HTTPException(403,"History changes are disabled in the hosted demo.")
    predictions = list(db.scalars(select(Prediction).where(Prediction.demo)))
    identifiers = [row.id for row in predictions]
    record_ids = {row.record_id for row in predictions}
    if identifiers:
        student_ids = list(db.scalars(select(AcademicRecord.student_id).where(AcademicRecord.id.in_(record_ids))))
        db.execute(delete(Recommendation).where(Recommendation.prediction_id.in_(identifiers)))
        db.execute(delete(Prediction).where(Prediction.id.in_(identifiers)))
        db.execute(delete(AcademicRecord).where(AcademicRecord.id.in_(record_ids),
                   ~exists(select(Prediction.id).where(Prediction.record_id == AcademicRecord.id))))
        db.execute(delete(Student).where(Student.id.in_(student_ids),
                   ~exists(select(AcademicRecord.id).where(AcademicRecord.student_id == Student.id))))
    db.commit()
    return {"removed":len(identifiers)}
