from pathlib import Path
from io import BytesIO
from urllib.request import urlopen
from zipfile import ZipFile

URL = "https://www.kaggle.com/api/v1/datasets/download/lainguyn123/student-performance-factors"
destination = Path(__file__).resolve().parents[1]/"data/raw/student_performance.csv"
with urlopen(URL,timeout=60) as response, ZipFile(BytesIO(response.read())) as archive:
    data = archive.read("StudentPerformanceFactors.csv")
destination.parent.mkdir(parents=True,exist_ok=True)
destination.write_bytes(data)
print(destination)

