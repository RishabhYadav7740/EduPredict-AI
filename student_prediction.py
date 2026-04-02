# ==========================================
# Student Performance Prediction Project
# ==========================================

# Import Libraries
import pandas as pd
import numpy as np

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error
from sklearn.metrics import r2_score

import joblib


# ==========================================
# Load Dataset
# ==========================================

print("Loading dataset...")

df = pd.read_csv("data/student_performance.csv")

print("Dataset loaded successfully")

print(df.head())


# ==========================================
# Data Cleaning
# ==========================================

# Remove student_id if exists

if "student_id" in df.columns:
    df = df.drop("student_id", axis=1)

# Remove duplicates

df = df.drop_duplicates()

# Check missing values

print("\nMissing values:")
print(df.isnull().sum())


# ==========================================
# Feature Selection & Encoding
# ==========================================

encoder = LabelEncoder()

categorical_columns = df.select_dtypes(include="object").columns

for col in categorical_columns:
    df[col] = encoder.fit_transform(df[col])


# ==========================================
# Exploratory Data Analysis (EDA)
# ==========================================

print("\nCreating visualizations...")

# Correlation Heatmap

plt.figure(figsize=(12, 8))

sns.heatmap(
    df.corr(),
    annot=True,
    cmap="coolwarm"
)

plt.title("Correlation Heatmap")

plt.savefig("plots/correlation_heatmap.png")

plt.close()


# Study Hours vs Exam Score

plt.figure(figsize=(8, 5))

sns.scatterplot(
    x="study_hours_per_day",
    y="exam_score",
    data=df
)

plt.title("Study Hours vs Exam Score")

plt.savefig("plots/study_vs_score.png")

plt.close()


# Attendance vs Exam Score

plt.figure(figsize=(8, 5))

sns.scatterplot(
    x="attendance_percentage",
    y="exam_score",
    data=df
)

plt.title("Attendance vs Exam Score")

plt.savefig("plots/attendance_vs_score.png")

plt.close()


# ==========================================
# Define Features and Target
# ==========================================

X = df.drop("exam_score", axis=1)

y = df["exam_score"]


# ==========================================
# Train Test Split
# ==========================================

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)


# ==========================================
# Train Models
# ==========================================

print("\nTraining models...")

# Linear Regression

lr_model = LinearRegression()

lr_model.fit(
    X_train,
    y_train
)

# Random Forest

rf_model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

rf_model.fit(
    X_train,
    y_train
)


# ==========================================
# Predictions
# ==========================================

predictions = rf_model.predict(X_test)


# ==========================================
# Model Evaluation
# ==========================================

mae = mean_absolute_error(
    y_test,
    predictions
)

mse = mean_squared_error(
    y_test,
    predictions
)

rmse = np.sqrt(mse)

r2 = r2_score(
    y_test,
    predictions
)

print("\nModel Performance")

print("MAE:", mae)

print("RMSE:", rmse)

print("R2 Score:", r2)


# ==========================================
# Feature Importance
# ==========================================

importance = rf_model.feature_importances_

features = X.columns

importance_df = pd.DataFrame({
    "Feature": features,
    "Importance": importance
})

importance_df = importance_df.sort_values(
    by="Importance",
    ascending=False
)

print("\nFeature Importance:")

print(importance_df)


# Plot Feature Importance

plt.figure(figsize=(10, 6))

sns.barplot(
    x="Importance",
    y="Feature",
    data=importance_df
)

plt.title("Feature Importance")

plt.savefig("plots/feature_importance.png")

plt.close()


# ==========================================
# Save Model
# ==========================================

joblib.dump(
    rf_model,
    "model/student_model.pkl"
)

print("\nModel saved successfully")

# ================================
# Predict Student Score
# ================================

# Example new student data

new_student = [[
    1,     # gender
    6,     # study_hours_per_day
    0,     # part_time_job
    2,     # diet_quality
    1,     # parental_education_level
    1,     # internet_quality
    92,    # attendance_percentage
    7,     # sleep_hours
    3,     # mental_health_rating
    2,     # extracurricular_participation
    1,     # social_media_hours
    4,     # previous_exam_score
    1,     # tutoring_sessions
    3      # absences
]]

prediction = rf_model.predict(new_student)

print("\nPredicted Student Exam Score:")

print(prediction)

# To print First 5 predicted exam scores
print(predictions[:5])

# To compare actual and predicted score
comparison = pd.DataFrame({

    "Actual Score": y_test,

    "Predicted Score": predictions

})

print(comparison.head())