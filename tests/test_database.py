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
