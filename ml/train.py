import json
import math
from datetime import datetime, timezone
from hashlib import sha256
import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import sklearn
from sklearn.base import clone
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.model_selection import KFold, RandomizedSearchCV, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer
from sklearn.tree import DecisionTreeRegressor
from xgboost import XGBRegressor
from .evaluate import evaluate, predict_scores
from .feature_engineering import engagement
from .preprocessing import CATEGORY, FIELDS, NUMERIC, RAW, ROOT, TARGET, load_data, transformer

SEED = 42
MODELS = ROOT / "models"
FIGURES = ROOT / "reports/figures"

def save_json(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf-8")

def finish_plot(name):
    plt.tight_layout()
    plt.savefig(FIGURES / (name + ".png"), dpi=140)
    plt.close()

def main():
    data = load_data()
    for directory in (MODELS, FIGURES, ROOT/"data/processed", ROOT/"data/samples"):
        directory.mkdir(parents=True, exist_ok=True)
    data.to_csv(ROOT/"data/processed/cleaned_data.csv", index=False)
    data[list(FIELDS)].head(15).to_csv(ROOT/"data/samples/sample_students.csv", index=False)
    X, y = data[list(FIELDS)], data[TARGET]
    X_train, X_hold, y_train, y_hold = train_test_split(X, y, test_size=.30, random_state=SEED)
    X_cal, X_test, y_cal, y_test = train_test_split(X_hold, y_hold, test_size=.5, random_state=SEED)
    cv = KFold(5, shuffle=True, random_state=SEED)
    regressors = {
        "Dummy": DummyRegressor(strategy="median"), "Linear Regression": LinearRegression(),
        "Ridge": Ridge(), "Decision Tree": DecisionTreeRegressor(max_depth=6, random_state=SEED),
        "Random Forest": RandomForestRegressor(n_estimators=100, min_samples_leaf=4, random_state=SEED, n_jobs=2),
        "Gradient Boosting": GradientBoostingRegressor(random_state=SEED),
        "XGBoost": XGBRegressor(n_estimators=100, max_depth=3, n_jobs=2, random_state=SEED),
    }
    candidates = {}
    for name, estimator in regressors.items():
        pipe = make_pipeline(transformer(NUMERIC), estimator)
        cv_mae = -cross_val_score(pipe, X_train, y_train, cv=cv, scoring="neg_mean_absolute_error").mean()
        candidates[name] = (pipe.fit(X_train, y_train), float(cv_mae))
        print(name, round(cv_mae, 4), flush=True)
    interaction = make_pipeline(FunctionTransformer(engagement), transformer([*NUMERIC, "Study_Attendance"]), Ridge())
    candidates["Ridge with interaction"] = (
        interaction.fit(X_train, y_train),
        float(-cross_val_score(interaction, X_train, y_train, cv=cv, scoring="neg_mean_absolute_error").mean()),
    )
    tuned = RandomizedSearchCV(make_pipeline(transformer(NUMERIC), Ridge()),
        {"ridge__alpha": np.logspace(-3, 3, 30)}, random_state=SEED, n_iter=12,
        scoring="neg_mean_absolute_error", cv=cv)
    tuned.fit(X_train, y_train)
    candidates["Ridge tuned"] = (tuned.best_estimator_, float(-tuned.best_score_))
    # Use validation MAE to compare candidates. Split validation before any model selection.
    X_val, X_interval, y_val, y_interval = train_test_split(X_cal, y_cal, test_size=.5, random_state=SEED)
    validation = {name: evaluate(pipe, X_val, y_val) for name, (pipe, _) in candidates.items()}
    best_mae = min(item["mae"] for name, item in validation.items() if name != "Dummy")
    eligible = [name for name in ("Linear Regression", "Ridge", "Ridge tuned")
                if validation[name]["mae"] <= best_mae + .02]
    selected = eligible[0] if eligible else min(validation, key=lambda n: validation[n]["mae"] if n != "Dummy" else math.inf)
    pipeline = candidates[selected][0]
    residuals = np.abs(y_interval.to_numpy() - predict_scores(pipeline, X_interval))
    q = float(np.sort(residuals)[min(len(residuals), math.ceil((len(residuals)+1)*.9))-1])
    predicted = predict_scores(pipeline, X_test)
    held = y_test.to_numpy()
    rows = [{"model":name, "cv_mae":score, "validation_mae":validation[name]["mae"],
             **evaluate(pipe,X_test,y_test)} for name,(pipe,score) in candidates.items()]
    comparison = pd.DataFrame(rows)
    comparison.to_csv(MODELS/"model_comparison.csv", index=False)
    importance = permutation_importance(pipeline, X_test, y_test, scoring="neg_mean_absolute_error",
                                        n_repeats=8, random_state=SEED)
    features = [dict(key=k,label=label,unit=unit,min=lo,max=hi,sample=sample,
                     training_min=float(X_train[k].min()) if k in NUMERIC else None,
                     training_max=float(X_train[k].max()) if k in NUMERIC else None,
                     options=["Yes","No"] if k == CATEGORY else None)
                for k,(label,unit,lo,hi,sample) in FIELDS.items()]
    fingerprint = sha256(RAW.read_bytes()).hexdigest()
    groups = pd.DataFrame({"attendance": X_test.Attendance.to_numpy(), "error": np.abs(held-predicted)})
    group_errors = groups.groupby(pd.cut(groups.attendance, [0,70,85,100], include_lowest=True),
                                  observed=True).error.agg(["size","mean"]).reset_index()
    metrics = dict(**next(row for row in rows if row["model"] == selected), comparison=rows,
                   interval=dict(nominal=.9, radius=q, coverage=float(np.mean(np.abs(held-predicted)<=q)),
                                 calibration_rows=len(residuals), test_rows=len(held)),
                   points=[dict(actual=int(a), predicted=round(float(p),3), residual=round(float(a-p),3))
                           for a,p in zip(held,predicted)],
                   importance=[dict(feature=k,value=float(v)) for k,v in zip(FIELDS,importance.importances_mean)],
                   attendance_error=[dict(band=str(r.attendance),count=int(r["size"]),mae=float(r["mean"]))
                                     for _,r in group_errors.iterrows()])
    metadata = dict(model=selected, version=f"1.0-{fingerprint[:8]}", records=len(data),
                    features=len(FIELDS), trained_at=datetime.now(timezone.utc).isoformat(),
                    data_sha256=fingerprint, sklearn=sklearn.__version__, train_rows=len(X_train),
                    validation_rows=len(X_val), test_rows=len(X_test),
                    source="https://www.kaggle.com/datasets/lainguyn123/student-performance-factors",
                    limitations=["Publisher does not document a representative sampling frame.",
                                 "What-if scenarios describe model behavior and do not establish causal effects.",
                                 "A split-conformal interval estimates marginal coverage for similar records."])
    joblib.dump(dict(pipeline=pipeline, reference=X_train.sample(12, random_state=SEED),
                    radius=q, metadata=metadata), MODELS/"student_pipeline.pkl", compress=3)
    save_json(MODELS/"metrics.json",metrics)
    save_json(MODELS/"features.json",features)
    save_json(MODELS/"model_metadata.json",metadata)
    data.sample(500, random_state=SEED).to_json(MODELS/"observations.json",orient="records")
    sns.set_theme(style="whitegrid")
    for field in NUMERIC:
        sns.scatterplot(data=data,x=field,y=TARGET,alpha=.23)
        finish_plot(field + "_vs_exam")
    sns.heatmap(data.select_dtypes("number").corr(),annot=True,fmt=".2f",cmap="vlag")
    finish_plot("correlations")
    sns.histplot(data[TARGET],bins=30)
    finish_plot("exam_distribution")
    sns.boxplot(x=data.Attendance)
    finish_plot("attendance_box")
    sns.pairplot(data[[*NUMERIC,TARGET]].sample(600,random_state=SEED),corner=True,plot_kws={"s":9,"alpha":.4})
    finish_plot("feature_distributions")
    sns.scatterplot(x=held,y=predicted,alpha=.5)
    plt.xlabel("Observed exam score"); plt.ylabel("Predicted exam score")
    finish_plot("actual_predicted")
    sns.histplot(held-predicted,bins=40)
    plt.xlabel("Residual (observed minus predicted)")
    finish_plot("residual_distribution")
    sns.scatterplot(x=predicted,y=held-predicted,alpha=.5)
    plt.axhline(0,color="gray"); plt.xlabel("Predicted score"); plt.ylabel("Residual")
    finish_plot("residual_vs_predicted")
    for key in ("mae","rmse","r2"):
        sns.barplot(data=comparison,y="model",x=key,color="#6366f1")
        finish_plot("comparison_"+key)
    sns.barplot(x=importance.importances_mean,y=list(FIELDS),color="#6366f1")
    plt.xlabel("Held-out MAE increase after permutation")
    finish_plot("feature_importance")
    (ROOT/"reports/evaluation_report.md").write_text(
        f"# Held-out evaluation\n\n{selected} was selected on validation MAE, with a 0.02-point preference for simple linear models. "
        f"Test MAE was **{metrics['mae']:.3f}**, RMSE **{metrics['rmse']:.3f}**, and R² **{metrics['r2']:.3f}**. "
        f"The 90% split-conformal interval covered **{metrics['interval']['coverage']:.1%}** of {len(held)} test records. "
        f"Dummy test MAE was **{rows[0]['mae']:.3f}**.\n\n"
        "Model comparisons and attendance-band errors are saved in the JSON and CSV artifacts. "
        "Cross-validation and tuning used training data. Validation selected the model, independent calibration set the interval, "
        "and test data was reserved for evaluation. The cohort has undocumented sampling provenance.\n",encoding="utf-8")
    print(selected, json.dumps({k:metrics[k] for k in ("mae","rmse","r2","interval")}),flush=True)

if __name__ == "__main__":
    main()


