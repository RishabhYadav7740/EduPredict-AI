from fastapi import APIRouter, Depends, HTTPException
from backend.database import session
from backend.config import public_demo
from backend.schemas import Scenario
from backend.services.prediction_service import estimate, persist

router = APIRouter(tags=["Scenarios"])

@router.post("/what-if")
def compare(request: Scenario, db=Depends(session)):
    if request.baseline.Previous_Scores != request.alternative.Previous_Scores:
        raise HTTPException(422,"Previous scores must match across scenarios.")
    if request.save and public_demo:
        raise HTTPException(403,"Scenario saving is available in the local app.")
    base = estimate(request.baseline.model_dump(),request.demo)
    alternative = estimate(request.alternative.model_dump(),request.demo)
    if request.save:
        persist(db,alternative)
        db.commit()
    return dict(baseline=base,alternative=alternative,delta=round(alternative["score"]-base["score"],2),
                target=request.target,reaches_target=alternative["score"]>=request.target,saved=request.save)

