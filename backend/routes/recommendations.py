from fastapi import APIRouter, Depends, HTTPException
from backend.database import session
from backend.models import Prediction
from backend.schemas import Plan
from backend.services.prediction_service import estimate, features
from backend.services.student_numbers import prediction_result
from ml.predict import score
from ml.recommendations import alternative

router = APIRouter(tags=["Recommendations"])

@router.post("/recommendations")
def plan(request: Plan, db=Depends(session)):
    if bool(request.profile) == bool(request.prediction_id):
        raise HTTPException(422,"Provide one profile or one prediction ID.")
    if request.prediction_id:
        prediction = db.get(Prediction,str(request.prediction_id))
        if not prediction:
            raise HTTPException(404,"Prediction not found.")
        result = prediction_result(prediction)
    else:
        result = estimate(request.profile.model_dump())
    scenario = alternative(result["profile"],features())
    modeled = round(score(scenario),2)
    return dict(current=result, scenario=scenario, modeled_score=modeled,
                target=request.target,reaches_target=modeled>=request.target,
                routine=["Monday · Review prior assessment errors.",
                         "Tuesday–Thursday · Practice a topic in each scheduled block.",
                         "Friday · Take a short timed quiz and log mistakes.",
                         "Weekend · Review the log and schedule next week's sessions."])
