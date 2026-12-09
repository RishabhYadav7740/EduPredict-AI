"""Seed marked demo predictions by calling the live model endpoint."""
import argparse
import csv
from pathlib import Path
import urllib.request
import json

parser = argparse.ArgumentParser()
parser.add_argument("--api",default="http://127.0.0.1:8000")
args = parser.parse_args()
source = Path(__file__).resolve().parents[1]/"data/samples/sample_students.csv"
with source.open(encoding="utf-8",newline="") as file:
    profiles=list(csv.DictReader(file))
for profile in profiles:
    body=json.dumps({"profile":profile,"demo":True}).encode()
    request=urllib.request.Request(args.api.rstrip("/")+"/predict",data=body,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(request) as response:
        result=json.load(response)
    print(result["student_id"],result["score"])

