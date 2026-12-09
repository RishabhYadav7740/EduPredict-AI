import os
from dotenv import load_dotenv
from ml.preprocessing import ROOT

load_dotenv(ROOT / ".env")
database_url = os.getenv("DATABASE_URL", f"sqlite:///{ROOT / 'database/local.sqlite3'}")
if database_url.startswith(("postgres://", "postgresql://")):
    database_url = "postgresql+psycopg://" + database_url.split("://", 1)[1]
origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
pass_mark = float(os.getenv("PASS_MARK", "50"))
if not 0 < pass_mark <= 60:
    raise ValueError("PASS_MARK must be greater than zero and at most 60.")
public_demo = os.getenv("PUBLIC_DEMO", "0") == "1" or os.getenv("VERCEL") == "1"

