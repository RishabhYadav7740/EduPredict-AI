from sqlalchemy import select
from sqlalchemy.orm import joinedload
from backend.models import Prediction
from backend.config import pass_mark

def rows(db, filters, sort="newest"):
    stmt = select(Prediction).options(joinedload(Prediction.record))
    if filters.category:
        stmt = stmt.where(Prediction.category == filters.category)
    if filters.start:
        stmt = stmt.where(Prediction.timestamp >= filters.start.isoformat())
    if filters.end:
        stmt = stmt.where(Prediction.timestamp <= filters.end.isoformat()+"T23:59:59.999999+00:00")
    order = {"newest":Prediction.timestamp.desc(),"oldest":Prediction.timestamp.asc(),
             "highest":Prediction.score.desc(),"lowest":Prediction.score.asc()}
    for prediction in db.scalars(stmt.order_by(order[sort], Prediction.id)):
        result = prediction.result
        if filters.search.lower() in result["student_id"].lower() and (
            filters.min_attendance <= result["profile"]["Attendance"] <= filters.max_attendance
        ):
            yield result

def summarize(records):
    def mean(values):
        return round(sum(values)/len(values),2) if values else None
    return dict(students=len({r["student_id"] for r in records}),predictions=len(records),
        average_score=mean([r["score"] for r in records]),
        average_attendance=mean([r["profile"]["Attendance"] for r in records]),
        average_study=mean([r["profile"]["Hours_Studied"] for r in records]),
        average_previous=mean([r["profile"]["Previous_Scores"] for r in records]),
        below=sum(r["category"] == "Below threshold" for r in records),pass_mark=pass_mark,
        average_change=mean([r["score"]-r["profile"]["Previous_Scores"] for r in records]))

