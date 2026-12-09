import pandas as pd
from ml.preprocessing import CATEGORY,FIELDS,NUMERIC,TARGET,load_data,transformer

def test_selected_fields_and_transform():
    frame=load_data()
    assert list(frame)==[*FIELDS,TARGET]
    assert frame[TARGET].between(0,100).all()
    pre=transformer(NUMERIC).fit(frame.head(100))
    unknown=frame.head(1).copy()
    unknown[CATEGORY]="None of the above"
    unknown[NUMERIC[0]]=float("nan")
    assert pre.transform(unknown).shape==(1,len(NUMERIC)+2)

