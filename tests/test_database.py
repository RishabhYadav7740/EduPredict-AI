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

