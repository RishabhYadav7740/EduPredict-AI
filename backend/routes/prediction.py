import csv
import io
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from pydantic import ValidationError
from backend.database import session
from backend.models import Prediction, Student
from backend.schemas import PredictRequest, PredictionResponse, Profile
from backend.services.prediction_service import estimate, persist
from backend.services.student_numbers import prediction_result

router = APIRouter(tags=["Predictions"])

@router.post("/predict", response_model=PredictionResponse, status_code=201)
def predict(request: PredictRequest, db=Depends(session)):
    student = db.get(Student,str(request.student_id)) if request.student_id else None
    if request.student_id and not student:
        raise HTTPException(404,"Student not found.")
    result = persist(db,estimate(request.profile.model_dump(),request.demo),student)
    db.commit()
    return result

@router.post("/predict/batch", response_model=list[PredictionResponse], status_code=201)
def batch(file: UploadFile, db=Depends(session)):
    if not (file.filename or "").lower().endswith(".csv"):
        raise HTTPException(415,"Upload a .csv file.")
    payload = file.file.read(512001)
    if len(payload) > 512000:
        raise HTTPException(413,"CSV exceeds 500 KiB.")
    try:
        reader = csv.DictReader(io.StringIO(payload.decode("utf-8-sig")),strict=True)
        if len(reader.fieldnames or []) != len(Profile.model_fields) or set(reader.fieldnames or []) != set(Profile.model_fields):
            raise HTTPException(422,"CSV headers must match the downloadable sample.")
        profiles = []
        for index, row in enumerate(reader,2):
            if len(profiles) == 100:
                raise HTTPException(422,"Upload at most 100 records per batch.")
            try:
                profiles.append(Profile.model_validate(row).model_dump())
            except ValidationError as exc:
                fields = ", ".join(str(error["loc"][0]) for error in exc.errors())
                raise HTTPException(422,f"CSV row {index} has invalid values in {fields}.") from exc
    except (UnicodeDecodeError,csv.Error) as exc:
        raise HTTPException(422,"Upload a valid UTF-8 CSV.") from exc
    if not profiles:
        raise HTTPException(422,"CSV contains no records.")
    results = [persist(db,estimate(profile)) for profile in profiles]
    db.commit()
    return results

@router.get("/predictions/{prediction_id}",response_model=PredictionResponse)
def detail(prediction_id: UUID, db=Depends(session)):
    prediction = db.get(Prediction,str(prediction_id))
    if not prediction:
        raise HTTPException(404,"Prediction not found.")
    return prediction_result(prediction)
