from time import perf_counter
import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, median_absolute_error, r2_score

def predict_scores(model, frame):
    return np.clip(model.predict(frame), 0, 100)

def score_points(actual, predicted):
    return [dict(actual=float(a), predicted=round(float(p), 3), residual=round(float(a-p), 3))
            for a, p in zip(actual, predicted, strict=True)]

def evaluate(model, frame, target):
    start = perf_counter()
    scores = predict_scores(model, frame)
    latency = (perf_counter() - start) * 1000 / len(frame)
    mse = mean_squared_error(target, scores)
    return dict(mae=mean_absolute_error(target, scores), mse=mse, rmse=mse ** .5,
                median_ae=median_absolute_error(target, scores), r2=r2_score(target, scores),
                latency_ms_per_row=latency)

