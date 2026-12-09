import json
from functools import lru_cache
import joblib
import pandas as pd
from .evaluate import predict_scores
from .preprocessing import ROOT

def artifact(name):
    return json.loads((ROOT/"models"/f"{name}.json").read_text(encoding="utf-8"))

@lru_cache(maxsize=1)
def model():
    return joblib.load(ROOT/"models/student_pipeline.pkl")

def score(profile):
    return float(predict_scores(model()["pipeline"],pd.DataFrame([profile]))[0])

