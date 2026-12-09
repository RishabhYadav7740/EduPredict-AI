from fastapi import APIRouter
from backend.config import pass_mark, public_demo
from backend.services.prediction_service import features
from ml.predict import artifact, model

router = APIRouter(tags=["Model"])

@router.get("/model/info")
def info():
    return {**model()["metadata"],"pass_mark":pass_mark,"public_demo":public_demo}

@router.get("/model/features")
def feature_info():
    return features()

@router.get("/model/metrics")
def metrics():
    return artifact("metrics")

