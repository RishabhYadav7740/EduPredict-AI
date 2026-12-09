import pytest
from ml.predict import artifact,model,score

def test_saved_pipeline(profile):
    assert 0<=score(profile)<=100
    assert score(profile)==pytest.approx(score(dict(reversed(list(profile.items())))))
    assert model()["radius"]>0
    metrics=artifact("metrics")
    assert len(metrics["comparison"])>=7
    assert metrics["mae"]<next(row["mae"] for row in metrics["comparison"] if row["model"]=="Dummy")
    assert metrics["rmse"]**2==pytest.approx(metrics["mse"])
    assert metrics["interval"]["coverage"]==pytest.approx(sum(
        abs(p["residual"])<=metrics["interval"]["radius"] for p in metrics["points"])/len(metrics["points"]),abs=.002)

