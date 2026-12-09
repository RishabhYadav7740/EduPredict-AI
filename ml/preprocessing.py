from pathlib import Path
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

SEED = 42
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/student_performance.csv"
TARGET = "Exam_Score"
FIELDS = {
    "Previous_Scores": ("Previous exam score", "points", 0, 100, 75),
    "Attendance": ("Attendance", "%", 0, 100, 85),
    "Hours_Studied": ("Study hours", "hours/week", 0, 100, 20),
    "Sleep_Hours": ("Sleep", "hours/night", 0, 24, 7),
    "Tutoring_Sessions": ("Tutoring", "sessions/month", 0, 30, 1),
    "Extracurricular_Activities": ("Extracurricular activities", "choice", None, None, "Yes"),
}
NUMERIC = list(FIELDS)[:-1]
CATEGORY = list(FIELDS)[-1]

def load_data():
    frame = pd.read_csv(RAW).drop_duplicates()[[*FIELDS, TARGET]].copy()
    for key in [*NUMERIC, TARGET]:
        frame[key] = pd.to_numeric(frame[key], errors="coerce")
    return frame.loc[frame[TARGET].between(0, 100)].reset_index(drop=True)

def split_data(data):
    X, y = data[list(FIELDS)], data[TARGET]
    X_train, X_hold, y_train, y_hold = train_test_split(X, y, test_size=.30, random_state=SEED)
    X_cal, X_test, y_cal, y_test = train_test_split(X_hold, y_hold, test_size=.5, random_state=SEED)
    return X_train, X_cal, X_test, y_train, y_cal, y_test

def transformer(numeric):
    return ColumnTransformer([
        ("numeric", make_pipeline(SimpleImputer(strategy="median"), StandardScaler()), numeric),
        ("category", make_pipeline(SimpleImputer(strategy="most_frequent"),
                                    OneHotEncoder(handle_unknown="ignore", sparse_output=False)), [CATEGORY]),
    ])

