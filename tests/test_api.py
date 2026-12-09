from io import StringIO
import csv
import pytest

@pytest.mark.parametrize("path",["/health","/docs","/students","/predictions","/analytics","/analytics/observations",
                                "/model/metrics","/model/features","/model/info","/sample"])
def test_public_gets(client,path):
    assert client.get(path).status_code == 200

@pytest.mark.parametrize("field,value",[("Attendance",101),("Hours_Studied",-1),("Previous_Scores",110),
                                         ("Sleep_Hours",25),("Tutoring_Sessions",1.2),
                                         ("Extracurricular_Activities","Maybe")])
def test_validation(client,profile,field,value):
    assert client.post("/predict",json={"profile":{**profile,field:value}}).status_code == 422

def test_missing(client,profile):
    profile.pop("Attendance")
    assert client.post("/predict",json={"profile":profile}).status_code == 422

def test_prediction_and_filters(client,profile):
    response = client.post("/predict",json={"profile":profile})
    assert response.status_code == 201,response.text
    data = response.json()
    assert 0<=data["score"]<=100
    assert data["interval"][0]<=data["score"]<=data["interval"][1]
    assert abs(data["baseline"]+sum(item["value"] for item in data["contributions"])-data["score"])<.015
    assert client.get("/predictions/"+data["id"]).json()==data
    assert client.get("/students/"+data["student_id"]).json()["predictions"]==[data]
    assert client.get("/analytics",params={"search":data["student_id"]}).json()["kpis"]["predictions"]==1
    assert client.get("/predictions",params={"search":data["student_id"],"min_attendance":86}).json()["total"]==0

def test_csv(client,profile):
    buf = StringIO()
    writer = csv.DictWriter(buf,fieldnames=list(profile))
    writer.writeheader()
    writer.writerow(profile)
    response = client.post("/predict/batch",files={"file":("valid.csv",buf.getvalue(),"text/csv")})
    assert response.status_code==201,response.text
    assert len(response.json())==1
    assert client.post("/predict/batch",files={"file":("invalid.csv","A,B\n1,2","text/csv")}).status_code==422
    assert client.post("/predict/batch",files={"file":("invalid.txt","sample","text/plain")}).status_code==415
    assert client.post("/predict/batch",files={"file":("large.csv","a"*512001,"text/csv")}).status_code==413

def test_scenario(client,profile):
    total = client.get("/analytics").json()["kpis"]["predictions"]
    request = dict(baseline=profile,alternative={**profile,"Attendance":95},target=70,demo=True)
    result=client.post("/what-if",json=request).json()
    assert result["delta"]==round(result["alternative"]["score"]-result["baseline"]["score"],2)
    assert not result["saved"]
    assert client.get("/analytics").json()["kpis"]["predictions"]==total
    saved=client.post("/what-if",json={**request,"save":True}).json()
    assert saved["saved"] and saved["alternative"]["student_id"]
    assert client.get("/analytics").json()["kpis"]["predictions"]==total+1
    assert client.post("/what-if",json={**request,"alternative":{**profile,"Previous_Scores":76}}).status_code==422

