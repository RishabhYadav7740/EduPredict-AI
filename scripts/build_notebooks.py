"""Build and run the reproducible analysis notebooks using the active environment."""
from pathlib import Path
import nbformat as nbf
from nbclient import NotebookClient

root = Path(__file__).resolve().parents[1]
out = root/"notebooks"
out.mkdir(exist_ok=True)
common = """from pathlib import Path
import sys
root=Path.cwd()
if not (root/'ml').exists():
    root=root.parent
sys.path.insert(0,str(root))
import pandas as pd
from ml.preprocessing import ROOT, RAW, FIELDS, TARGET, load_data
from ml.predict import artifact
"""
notebooks = {
"01_eda": ("Exploratory data analysis","""raw=pd.read_csv(RAW)
print('Raw shape:',raw.shape,'Exact duplicates:',raw.duplicated().sum())
display(pd.DataFrame({'dtype':raw.dtypes,'missing':raw.isna().sum()}))
data=load_data()
display(data.describe(include='all').T)
print('Targets outside 0–100:',(~raw.Exam_Score.between(0,100)).sum())
print('Numeric correlations with exam score:')
display(data.select_dtypes('number').corr()[TARGET].sort_values(ascending=False))
display(data.groupby('Extracurricular_Activities')[TARGET].agg(['size','mean']))
from IPython.display import Image
for name in ['correlations','Hours_Studied_vs_exam','Attendance_vs_exam','Previous_Scores_vs_exam',
             'Sleep_Hours_vs_exam','Tutoring_Sessions_vs_exam','exam_distribution','attendance_box','feature_distributions']:
    display(Image(filename=str(ROOT/'reports/figures'/f'{name}.png')))"""),
"02_preprocessing": ("Preprocessing and engineered features","""from ml.preprocessing import NUMERIC,transformer
from ml.feature_engineering import engagement
from sklearn.model_selection import train_test_split
frame=load_data()
train,hold=train_test_split(frame,test_size=.3,random_state=42)
pre=transformer(NUMERIC).fit(train[list(FIELDS)])
print('Training and holdout:',len(train),len(hold))
print(pre.get_feature_names_out())
display(engagement(train.head())[['Hours_Studied','Attendance','Study_Attendance']])
display(pd.DataFrame(artifact('features')))"""),
"03_model_training": ("Model training and validation","""import os
os.chdir(ROOT)
from ml.train import main
main()
display(pd.read_csv(ROOT/'models/model_comparison.csv')[['model','cv_mae','validation_mae']])
display(artifact('model_metadata'))"""),
"04_model_evaluation": ("Held-out evaluation","""from IPython.display import Image
metrics=artifact('metrics')
display(pd.DataFrame(metrics['comparison']))
display(metrics['interval'])
display(pd.DataFrame(metrics['attendance_error']))
for name in ['actual_predicted','residual_distribution','residual_vs_predicted','comparison_mae','comparison_rmse','comparison_r2']:
    display(Image(filename=str(ROOT/'reports/figures'/f'{name}.png')))"""),
"05_explainable_ai": ("Model explanations","""from ml.explain import explain
from ml.predict import model,score
from IPython.display import Image
profile={field['key']:field['sample'] for field in artifact('features')}
bundle=model()
base,contributions=explain(bundle['pipeline'],profile,bundle['reference'])
print(f'Prediction {score(profile):.3f}; background {base:.3f}; contribution sum {sum(row["value"] for row in contributions):.3f}')
display(pd.DataFrame(contributions))
display(Image(filename=str(ROOT/'reports/figures/feature_importance.png')))"""),
}
for filename,(title,code) in notebooks.items():
    nb=nbf.v4.new_notebook(cells=[nbf.v4.new_markdown_cell("# "+title),nbf.v4.new_code_cell(common+code)],
        metadata={"kernelspec":{"name":"python3","display_name":"Python 3","language":"python"}})
    NotebookClient(nb,timeout=600,resources={"metadata":{"path":str(root)}}).execute()
    nbf.write(nb,out/(filename+".ipynb"))
    print("Executed",filename,flush=True)

