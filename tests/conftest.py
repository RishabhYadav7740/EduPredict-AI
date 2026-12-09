import os
import tempfile
from pathlib import Path
import pytest
from fastapi.testclient import TestClient

temp = tempfile.TemporaryDirectory()
os.environ["DATABASE_URL"] = "sqlite:///" + (Path(temp.name)/"tests.sqlite3").as_posix()
os.environ["PUBLIC_DEMO"] = "0"
from backend.main import app

@pytest.fixture
def client():
    with TestClient(app) as connection:
        yield connection

@pytest.fixture
def profile():
    return dict(Previous_Scores=75,Attendance=85,Hours_Studied=20,Sleep_Hours=7,
                Tutoring_Sessions=1,Extracurricular_Activities="Yes")


def pytest_sessionfinish(session, exitstatus):
    from backend.database import engine
    engine.dispose()
    temp.cleanup()
