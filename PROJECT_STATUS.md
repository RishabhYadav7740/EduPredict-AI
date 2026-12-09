# EduPredict AI project status

| Phase | Verified outcome |
| --- | --- |
| 1–3 · Tools, folder and source | Located Windows Desktop redirection, verified Python 3.14, Node 24, Git and VS Code, then switched delivery to D:\EduPredict-AI. Preserved the original commit and upstream remote. |
| 4–5 · Dataset and EDA | Verified Kaggle CC0 metadata, compared the original, UCI and public student-habits schemas, and executed EDA with saved figures. |
| 6–10 · Model and explanation | Trained seven estimator families, tuned Ridge, measured an engineered interaction, selected Linear Regression and saved the complete pipeline. Independently calibrated and tested uncertainty. Implemented exact interventional Shapley contributions. |
| 11–13 · API and storage | Implemented FastAPI, Pydantic validation and SQLAlchemy with SQLite. All 24 pytest tests passed, including restart persistence and demo data cleanup. Newman passed 22 assertions over 22 live local requests. |
| 14–18 · Frontend and integration | Built all nine React views, live analytics, batch CSV flows, history, plans and simulated scenarios. The production build succeeded and npm audit reported zero vulnerabilities. |
| 19–20 · Browser QA | All three Edge Playwright tests passed across the nine pages and tested interactive flows. Saved desktop and mobile screenshots. |
| 21–22 · Packaging and launchers | Prepared Docker, PostgreSQL, Render and Vercel configuration. Verified start, stop, restart, browser launch and sample seeding from D:\EduPredict-AI. Docker and PostgreSQL were unavailable for local verification. |
| 23–24 · Portfolio delivery | Executed all five notebooks. Wrote evaluation, architecture and 45-question interview guides. Pushed the new private repository and verified GitHub Actions. |

## Reproduction and evidence

- `python -m ml.train` and `python scripts/build_notebooks.py` produced the model and five executed notebooks.
- `python -m pytest -q` completed with 24 passes and a Starlette test-client deprecation warning.
- `npm run build` completed. Vite reports a bundle-size advisory for the chart-heavy client.
- Postman collection executed through Newman with zero failed assertions.
- Edge Playwright suite completed with three passes and produced four screenshots.

## Production verification and limits

- Vercel production Playwright smoke test passed. All nine direct URLs, API health, 15 sample dashboard records and single prediction were verified on the public production alias.
- The GitHub App could not connect Vercel to the private repository. CLI deployment is available.
- Docker, PostgreSQL and Render are configured. Their live execution remains unverified.

