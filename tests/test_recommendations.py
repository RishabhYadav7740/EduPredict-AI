def test_plan(client,profile):
    response=client.post("/recommendations",json={"profile":profile,"target":75})
    assert response.status_code==200,response.text
    plan=response.json()
    assert plan["routine"] and plan["current"]["recommendations"]
    assert plan["scenario"]["Previous_Scores"]==profile["Previous_Scores"]
    assert plan["reaches_target"]==(plan["modeled_score"]>=75)
    stored=client.post("/predict",json={"profile":profile}).json()
    assert client.post("/recommendations",json={"prediction_id":stored["id"]}).json()["current"]==stored
    assert client.post("/recommendations",json={}).status_code==422

