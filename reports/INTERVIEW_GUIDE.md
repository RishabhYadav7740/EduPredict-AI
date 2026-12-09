# EduPredict AI interview guide

## 30 seconds

I built EduPredict AI to estimate exam scores from academic indicators and help users explore how a trained regression model responds to different profiles. I compared seven estimator families, selected Linear Regression on validation results and measured 1.229 MAE on the untouched test set. A FastAPI service runs the model, React shows predictions and Shapley explanations, and SQLAlchemy stores anonymous history locally.

## Two minutes

The original project compared Linear Regression and Random Forest on a dataset without prior scores. I selected a public 6,607-row dataset with attendance, study time and previous marks, then limited the model to six academic inputs. I split the data into training, validation, interval calibration and test sets. Each training fold fits its own imputation, scaling and encoding. I included a dummy baseline, compared linear and tree models, tried a study-attendance interaction and tuned Ridge. The final Linear Regression model was competitive on validation MAE and easy to explain. Test RMSE was 1.877 and R² was 0.719. The nominal 90% interval covered 93.1% in the same held-out dataset.

The API validates profiles and returns a continuous score, an interval, feature contributions and suggestions. The app supports single and batch prediction, history, evaluation, cohort analytics and coaching scenarios. Local writes use SQLAlchemy transactions, with SQLite as the fallback and PostgreSQL support for deployment. Shapley values decompose the model's answer around a reference sample. The dataset's provenance limits external claims, and scenarios describe modeled changes.

## Technical walkthrough

The saved Joblib artifact contains the fitted Pipeline, a 12-row training reference, interval radius and metadata. Exact interventional Shapley evaluates 64 feature subsets for six inputs, averaging each subset over that background. The resulting score decomposition includes clipping and preprocessing. Another held-out permutation calculation estimates global utility as an increase in MAE. The API validates fields with Pydantic and saves linked records through SQLAlchemy in one transaction. The scenario endpoint only writes records when its save flag is true in the local workspace.

## Interview questions

1. **Why is this regression?** The target is a continuous examination score.
2. **Why use this dataset?** It supplies prior marks, attendance and weekly study hours in one schema.
3. **How many raw rows are there?** The publisher CSV contains 6,607 rows.
4. **How many model inputs are there?** Six raw model features.
5. **Why exclude mental health?** It is sensitive and unnecessary for the demonstration.
6. **How do you handle protected fields?** The input contract excludes demographics and identifiers.
7. **Why use a Dummy Regressor?** Its median prediction gives a reference error without feature learning.
8. **Why include Linear Regression?** It tests whether additive effects are sufficient and provides a simple baseline.
9. **Why include Ridge?** L2 shrinkage can improve stability when features correlate.
10. **Why include Random Forest?** Bagged trees can model nonlinear thresholds and interactions.
11. **Why include a single decision tree?** It adds a readable nonlinear comparison and illustrates variance risk.
12. **Why include Gradient Boosting?** It tests whether sequential residual fitting improves score estimates.
13. **Why consider XGBoost?** It offers regularized boosting with explicit control of complexity.
14. **How did you choose the winner?** Validation MAE guides selection, with a 0.02-point tolerance favoring simple linear pipelines.
15. **What is MAE?** Mean absolute error, measured in exam score points.
16. **What is MSE?** Mean squared residual, measured in squared points.
17. **What is RMSE?** Square root of MSE, in points, with more sensitivity to large errors than MAE.
18. **What is R²?** The fraction of variance explained relative to a constant mean baseline under the standard definition.
19. **What is median absolute error?** The median of per-row absolute residuals.
20. **What is target leakage?** Use of evidence unavailable at the intended prediction time.
21. **How did you address leakage?** The target stays out of features, and every transform fits within training data.
22. **Why keep previous marks?** The field is documented as a prior score and is available in the prediction workflow.
23. **How are missing values handled?** Numeric medians and the most frequent categorical value are learned during training.
24. **How are categories encoded?** One-hot encoding preserves nominal semantics and tolerates unseen categories in the pipeline.
25. **Why scale inputs?** Scaling keeps the Ridge penalty comparable across numeric inputs.
26. **What feature engineering was tried?** Study hours weighted by attendance ratio.
27. **How did you control overfitting?** Use five-fold CV, limited tree complexity and independent validation.
28. **What is the evaluation split?** Roughly 70% train, 15% combined validation/calibration and 15% test.
29. **Why use a calibration set?** It estimates score uncertainty without tuning on the test set.
30. **What is conformal coverage?** A nominal marginal rate at which the interval contains similar future outcomes.
31. **Why clip predicted scores?** The documented exam scale ranges from zero to one hundred.
32. **How do you explain an individual score?** Compare feature subsets against a training background using exact interventional Shapley values.
33. **How is global importance computed?** Shuffle each feature in held-out data and measure the increase in MAE.
34. **Why avoid causal language?** Data relationships and model behavior do not identify intervention effects.
35. **How does the what-if tool work?** Run the same model on two profiles, hold previous marks fixed and compare outputs.
36. **How are suggestions created?** Input thresholds activate practical advice, and a bounded scenario illustrates a possible plan.
37. **How does FastAPI load the model?** Startup loads the Joblib artifact once per process and prepares the database schema.
38. **How does React call FastAPI?** Axios submits JSON or multipart CSV behind a development or deployment proxy.
39. **How are records linked?** Student records reference anonymous students, predictions reference academic inputs and recommendations reference predictions.
40. **Why support SQLite and PostgreSQL?** SQLite simplifies standalone use and PostgreSQL supports a server deployment.
41. **How does the dashboard get statistics?** FastAPI queries saved records and calculates filtered KPIs. React renders charts from those rows.
42. **How are bad batches handled?** The entire file is checked for headers, byte size, row count and field validity before writes.
43. **How do you assess bias?** Review error across attendance bands and document provenance and representativeness gaps.
44. **How would you improve the model?** Evaluate external cohorts with known sampling and a time-aware split if dates and IDs become available.
45. **What was measured?** Test MAE 1.229, RMSE 1.877, R² 0.719 and 93.1% held-out coverage for a nominal 90% interval.

## Résumé bullets

- Compared seven regression families in a reproducible scikit-learn workflow and attained 1.229 MAE, 1.877 RMSE and 0.719 R² on 991 untouched test records.
- Built nine React views and a FastAPI scoring service for single and CSV batch prediction, anonymous SQLAlchemy history and model-backed what-if comparisons.
- Implemented exact interventional Shapley explanations and a split-conformal interval with 93.1% measured holdout coverage.

