from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool
from .config import database_url, public_demo
from ml.preprocessing import ROOT

if public_demo:
    engine = create_engine("sqlite://", poolclass=StaticPool, connect_args={"check_same_thread": False})
else:
    if database_url.startswith("sqlite"):
        (ROOT/"database").mkdir(exist_ok=True)
    engine = create_engine(database_url, pool_pre_ping=True)

if engine.dialect.name == "sqlite":
    @event.listens_for(engine, "connect")
    def foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")

class Base(DeclarativeBase):
    pass

Session = sessionmaker(engine, expire_on_commit=False)

def session():
    with Session() as db:
        yield db


