from fastapi.testclient import TestClient
from backend.main import app

def test_restart_and_sample_cleanup(profile):
    with TestClient(app) as client:
        sample = client.post("/predict",json={"profile":profile,"demo":True}).json()
        normal = client.post("/predict",json={"profile":profile}).json()
    with TestClient(app) as restarted:
        assert restarted.get("/predictions/"+sample["id"]).status_code==200
        assert restarted.delete("/demo",params={"confirm":"demo"}).json()["removed"]>=1
        assert restarted.get("/predictions/"+sample["id"]).status_code==404
        assert restarted.get("/predictions/"+normal["id"]).status_code==200

def test_existing_students_receive_stable_searchable_numbers(profile):
    from backend.database import Base, Session, engine
    from backend.models import Student
    Base.metadata.create_all(engine)
    internal_id = "c3372ba5-1b2e-4307-9690-41535c6b17cb"
    with Session.begin() as db:
        db.add(Student(id=internal_id, created_at="2025-01-01T00:00:00Z"))
    with TestClient(app) as client:
        legacy = client.get("/students/"+internal_id).json()
        number = legacy["student_number"]
        assert isinstance(number, int) and number > 0
        for _ in range(2):
            saved = client.post("/predict",json={"profile":profile,"student_id":internal_id}).json()
            assert saved["student_number"] == number
        fresh = client.post("/predict",json={"profile":profile}).json()
        assert fresh["student_number"] > number
        matches = client.get("/predictions",params={"search":number}).json()["items"]
        assert len(matches) == 2 and {row["student_number"] for row in matches} == {number}
    with TestClient(app) as restarted:
        assert restarted.get("/students/"+internal_id).json()["student_number"] == number

def test_hosted_sample_ids_match_across_instances(monkeypatch):
    from sqlalchemy import create_engine, select
    from sqlalchemy.orm import sessionmaker
    from backend.database import Base
    from backend.models import Prediction
    from backend.services import demo_service

    sample_ids = []
    for _ in range(2):
        instance = create_engine("sqlite://")
        try:
            Base.metadata.create_all(instance)
            sessions = sessionmaker(instance)
            monkeypatch.setattr(demo_service, "Session", sessions)
            demo_service.seed_hosted_dashboard()
            with sessions() as db:
                sample_ids.append(sorted(
                    (row.id,row.result["student_id"],row.result["student_number"])
                    for row in db.scalars(select(Prediction))
                ))
        finally:
            instance.dispose()
    assert len(sample_ids[0]) == 60
    assert sample_ids[0] == sample_ids[1]
