import csv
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
            for row in csv.DictReader(file):
                profile = Profile.model_validate(row).model_dump()
                persist(db,estimate(profile,demo=True),seed=True)

