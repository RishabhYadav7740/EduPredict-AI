from datetime import datetime, timezone
from functools import lru_cache
from uuid import uuid4
from backend.config import pass_mark, public_demo
from backend.models import AcademicRecord, Prediction, Recommendation, Student, StudentNumber
from ml.explain import explain
from ml.predict import artifact, model, score
from ml.recommendations import suggestions

features = lru_cache(maxsize=1)(lambda: artifact("features"))

def category(score_value):
    for limit, name in [(pass_mark,"Below threshold"),(60,"Developing"),(70,"Satisfactory"),
                        (80,"Strong"),(101,"Excellent")]:
        if score_value < limit:
            return name

def estimate(profile, demo=False):
    bundle = model()
    value = score(profile)
    radius = bundle["radius"]
    baseline, contributions = explain(bundle["pipeline"],profile,bundle["reference"])
    warnings = [f"{f['label']} is outside the observed training range."
                for f in features() if f["training_min"] is not None
                and not f["training_min"] <= profile[f["key"]] <= f["training_max"]]
    return dict(id=str(uuid4()),student_id=None,student_number=None,profile=profile,score=round(value,2),
                category=category(value), interval=[round(max(0,value-radius),2),round(min(100,value+radius),2)],
                baseline=baseline,contributions=contributions,warnings=warnings,
                recommendations=suggestions(profile),version=bundle["metadata"]["version"],
                timestamp=datetime.now(timezone.utc).isoformat(),demo=demo)

def persist(db, result, student=None, *, seed_student_id=None):
    if public_demo and seed_student_id is None:
        return result
    timestamp = result["timestamp"]
    if student is None:
        student = Student(id=seed_student_id or str(uuid4()),created_at=timestamp,display_number=StudentNumber())
        db.add(student)
        db.flush()
    result["student_number"] = student.display_number.number
    result["student_id"] = student.id
    record = AcademicRecord(id=str(uuid4()),inputs=result["profile"],created_at=timestamp)
    student.records.append(record)
    prediction = Prediction(id=result["id"],score=result["score"],category=result["category"],
                            timestamp=timestamp,demo=result["demo"],result=result.copy())
    record.predictions.append(prediction)
    prediction.recommendations = [Recommendation(**item,created_at=timestamp) for item in result["recommendations"]]
    return result
