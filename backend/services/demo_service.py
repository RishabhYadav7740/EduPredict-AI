import csv
from uuid import NAMESPACE_URL, uuid5
from sqlalchemy import select
from .prediction_service import estimate, persist
from backend.database import Session
from backend.models import Student
from backend.schemas import Profile
from ml.preprocessing import ROOT

def seed_hosted_dashboard():
    with Session.begin() as db:
        if db.scalar(select(Student.id).limit(1)):
            return
        with (ROOT/"data/samples/sample_students.csv").open(encoding="utf-8",newline="") as file:
            for row_number, row in enumerate(csv.DictReader(file), start=1):
                profile = Profile.model_validate(row)
                key = f"urn:edupredict:demo:{row_number}:{profile.model_dump_json()}"
                result = estimate(profile.model_dump(),demo=True)
                result["id"] = str(uuid5(NAMESPACE_URL,key+":prediction"))
                persist(db,result,seed_student_id=str(uuid5(NAMESPACE_URL,key+":student")))
