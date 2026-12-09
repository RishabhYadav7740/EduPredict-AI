from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from .config import origins, public_demo
from .database import Base, Session, engine
from .routes import prediction, students, analytics, recommendations, simulation, model_info
from ml.predict import model
from .services.demo_service import seed_hosted_dashboard
from .services.student_numbers import backfill_student_numbers

@asynccontextmanager
async def lifespan(_):
    model()
    Base.metadata.create_all(engine)
    backfill_student_numbers()
    if public_demo:
        seed_hosted_dashboard()
    yield

app = FastAPI(title="EduPredict AI",version="1.0.0",lifespan=lifespan,
              description="Academic score estimation for educational demonstration.")
app.add_middleware(CORSMiddleware,allow_origins=[s.strip() for s in origins if s.strip()],
                   allow_methods=["GET","POST","DELETE"],allow_headers=["Content-Type"])
for module in (prediction, students, analytics, recommendations, simulation, model_info):
    app.include_router(module.router)

@app.get("/health",tags=["System"])
def health():
    with Session() as db:
        db.execute(text("SELECT 1"))
    return dict(status="ok",version=model()["metadata"]["version"],public_demo=public_demo)
