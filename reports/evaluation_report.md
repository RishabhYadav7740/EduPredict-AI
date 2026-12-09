# Held-out evaluation

Linear Regression was selected on validation MAE, with a 0.02-point preference for simple linear models. Test MAE was **1.229**, RMSE **1.877**, and R² **0.719**. The 90% split-conformal interval covered **93.1%** of 991 test records. Dummy test MAE was **2.761**.

Model comparisons and attendance-band errors are saved in the JSON and CSV artifacts. Cross-validation and tuning used training data. Validation selected the model, independent calibration set the interval, and test data was reserved for evaluation. The cohort has undocumented sampling provenance.
