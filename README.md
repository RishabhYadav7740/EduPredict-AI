# EduPredict AI

Intelligent Student Performance Prediction and Academic Analytics

EduPredict AI estimates exam scores from previous marks, attendance, weekly study, sleep, tutoring and extracurricular participation. Rishabh Yadav built it as a B.Tech Data Science portfolio project based on the [original student-performance-prediction repository](https://github.com/RishabhYadav7740/student-performance-prediction).

The local workspace includes score prediction, CSV batches, anonymous history, an academic dashboard, historical cohort analysis, a study plan, scenario comparison and a model evaluation dashboard. The hosted demonstration accepts sample profiles and returns temporary estimates.

## Demo

[Live Vercel workspace](https://edupredict-ai-blush.vercel.app/) · [Hosted Swagger UI](https://edupredict-ai-blush.vercel.app/api/docs)

[Dashboard screenshot](reports/screenshots/dashboard.png) · [Prediction screenshot](reports/screenshots/prediction.png) · [Scenario screenshot](reports/screenshots/what-if.png) · [Mobile dark mode](reports/screenshots/mobile-dark.png)

## Results

The selected model is **Linear Regression**. It was trained on the public [Student Performance Factors dataset](https://www.kaggle.com/datasets/lainguyn123/student-performance-factors). The untouched test set has 991 records. The selected model achieved **1.229 MAE**, **1.877 RMSE** and **0.719 R²**. The nominal 90% conformal interval covered **93.1%** of the test set. See the [evaluation report](reports/evaluation_report.md), [comparison table](models/model_comparison.csv) and [dataset documentation](data/DATASET.md).

## Start on Windows

Install Python 3.14 and Node.js 24 if needed. Double-click `START_PROJECT.bat`. On first run it installs Python packages in `.venv` and JavaScript packages in `frontend/node_modules`. It uses project-local npm when npm is absent. With the default ports, open [dashboard](http://127.0.0.1:5173/dashboard), [API health](http://127.0.0.1:8000/health) or [Swagger UI](http://127.0.0.1:8000/docs). The launcher prints alternate URLs if a port is occupied. Double-click `STOP_PROJECT.bat` to stop the tracked services.

The local dashboard starts empty. Submit a sample profile or run `.venv/Scripts/python.exe scripts/seed_demo.py` while the backend is running. Demo records added by that script are marked and can be cleared from Student History.

## Structure

| Path | Contents |
| --- | --- |
| `ml/`, `models/` | Training, inference, Shapley explanations, metrics and model artifacts |
| `data/`, `notebooks/` | Dataset, schema, sample data and executed study notebooks |
| `backend/`, `database/` | FastAPI, SQLAlchemy models and PostgreSQL DDL |
| `frontend/` | React, Vite, Tailwind, Axios, React Router, Recharts and Lucide |
| `tests/` | Pytest and Postman requests |
| `reports/`, `logs/` | Evaluation figures, architecture, interview guide and development log |

## Reproduce and test

```powershell
powershell -File scripts/setup.ps1
.venv/Scripts/python.exe scripts/download_dataset.py
.venv/Scripts/python.exe -m ml.train
.venv/Scripts/python.exe scripts/build_notebooks.py
.venv/Scripts/python.exe -m pytest -q
```

For browser checks, start an isolated local instance with an empty SQLite file. In `frontend`, run `npm run test:e2e` with Edge installed. `EDUPREDICT_E2E_URL` and `EDUPREDICT_BROWSER` can select a different port and browser. The suite saves screenshots in `reports/screenshots`.

## API and data

Swagger documents each endpoint. `POST /predict` accepts a profile in a JSON envelope, `POST /predict/batch` accepts a multipart `file`, and `POST /what-if` accepts a baseline and alternative. `GET /predictions` supports pagination, sorting and filters. `GET /analytics` returns filtered metrics and records. Model metadata, required features and held-out evaluation are under `/model`. The Postman collection uses a local `baseUrl` variable.

SQLite stores anonymous student, academic record, prediction and recommendation rows. Set `DATABASE_URL` to use PostgreSQL. `PASS_MARK` defaults to 50. Further demonstration categories start at 60, 70 and 80. `CORS_ORIGINS` configures cross-origin clients. [Architecture and database design](reports/architecture.md).

## Deployment

Docker Compose starts the frontend, FastAPI and PostgreSQL. Run `docker compose up --build` with Docker installed. The compose service binds development ports to loopback. Render can build the backend using `render.yaml`. To deploy on Vercel, import the repository at its root and use the supplied configuration for the Vite frontend and Python API. A separate hosted API can be selected through `VITE_API_URL`; set its CORS origin to the deployed frontend URL.

The hosted demo returns predictions without retaining submitted inputs. Any hosted dashboard records are computed from the bundled sample dataset. Persistent multi-user history would require authentication, row-level access, durable PostgreSQL and a documented retention policy.

## Responsible use

Use public sample data or data you are authorized to process. Keep the local database and environment files out of Git. The dataset's collection process and external validity are undocumented. Predictions and modeled scenarios support educational exploration. Use actual assessment evidence and teacher judgment for grading, admission, scholarships and other consequential academic decisions.

Future work includes external cohort evaluation, richer uncertainty diagnostics and authenticated reporting.


