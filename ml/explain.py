from math import comb
import numpy as np
import pandas as pd
from .evaluate import predict_scores
from .preprocessing import FIELDS

def explain(pipeline, profile, reference):
    """Exact interventional Shapley values for the clipped model and finite background."""
    keys = list(FIELDS)
    n = len(keys)
    frames = [
        reference.assign(**{key: profile[key] for i, key in enumerate(keys) if mask & (1 << i)})
        for mask in range(1 << n)
    ]
    values = predict_scores(pipeline, pd.concat(frames,ignore_index=True)).reshape(len(frames),len(reference)).mean(1)
    contributions = np.zeros(n)
    for i in range(n):
        bit = 1 << i
        for mask in range(1 << n):
            if mask & bit == 0:
                contributions[i] += (values[mask | bit] - values[mask]) / (n * comb(n-1, mask.bit_count()))
    return round(float(values[0]),3), sorted(
        [dict(key=k,label=FIELDS[k][0],value=round(float(v),3)) for k,v in zip(keys,contributions)],
        key=lambda entry: -abs(entry["value"]))

