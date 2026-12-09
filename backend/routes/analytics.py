from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from fastapi.responses import FileResponse
from backend.database import session
from backend.schemas import Filters
from backend.services.analytics_service import rows, summarize
from ml.predict import artifact
from ml.preprocessing import ROOT

router = APIRouter(tags=["Analytics"])

@router.get("/analytics")
def analytics(filters: Filters=Depends(), db=Depends(session)):
    records = list(rows(db,filters))
    return dict(kpis=summarize(records), records=records,
                updated_at=datetime.now(timezone.utc).isoformat())

@router.get("/analytics/observations")
def observations():
    return artifact("observations")

@router.get("/sample")
def sample():
    return FileResponse(ROOT/"data/samples/sample_students.csv",filename="sample_students.csv")

