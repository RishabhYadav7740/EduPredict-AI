# Student Performance Factors

[Lainguyn123 on Kaggle](https://www.kaggle.com/datasets/lainguyn123/student-performance-factors). The Kaggle dataset API reports CC0 (public domain). The download contains 6,607 rows and 20 columns. The publisher gives limited information about collection and does not establish the cohort's authenticity or representativeness. Treat it as demonstration data of unverified provenance. Some secondary sources describe it as simulated.

| Field | Meaning |
| --- | --- |
| Previous_Scores | Previous assessment score in points out of 100, per the publisher's field description |
| Attendance | Attendance percentage |
| Hours_Studied | Study hours per week |
| Sleep_Hours | Sleep hours per night |
| Tutoring_Sessions | Tutoring sessions in the stated monthly window |
| Extracurricular_Activities | Yes/no participation |
| Exam_Score | Target exam score in points out of 100 |

Full-row duplicates are removed. Targets outside the documented 0–100 range are excluded, along with missing targets. Rare valid exam marks are retained. Numeric and categorical feature imputation is fitted on training data. Predictions are clipped to 0–100. Student identity, gender, learning disabilities and household information are excluded from the model. Separate previous scores are treated as available at inference based on the field definition. The source provides no dates or student keys for longitudinal validation.

| Alternative | Findings |
| --- | --- |
| Original GitHub CSV | 1,000 rows and 16 columns including ID and target. Daily study, attendance percentage and sleep are available. Previous marks are absent. It includes sensitive mental health information. Original source licensing and authenticity are not established in the repository. |
| UCI Student Performance | 649 Portuguese course rows, 30 features, no missing values. Real school data released under CC BY 4.0. Earlier period grades and absences are available. Study time is ordinal, attendance lacks a percentage and the outcome is a final course grade on 0–20. |
| Student Habits vs Exam Performance | Public synthetic demonstration dataset in the same family as the original CSV, typically listed with 1,000 rows. Attendance, daily study and exam scores are available. The commonly circulated schema omits prior scores. Verify the license on the specific publisher copy before redistribution. |

[Original repository](https://github.com/RishabhYadav7740/student-performance-prediction) · [UCI source](https://archive.ics.uci.edu/dataset/320/student+performance) · [Student Habits source](https://www.kaggle.com/datasets/jayaantanaath/student-habits-vs-exam-performance)

