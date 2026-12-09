"""Seed marked demo predictions by calling the live model endpoint."""
import argparse
import csv
from collections import Counter
from pathlib import Path
import urllib.request
import json

parser = argparse.ArgumentParser()
parser.add_argument("--api",default="http://127.0.0.1:8000")
args = parser.parse_args()
source = Path(__file__).resolve().parents[1]/"data/samples/sample_students.csv"
with source.open(encoding="utf-8",newline="") as file:
    profiles=list(csv.DictReader(file))
def profile_key(profile):
    return tuple((key, value if key == "Extracurricular_Activities" else float(value))
                 for key,value in sorted(profile.items()))

base = args.api.rstrip("/")
with urllib.request.urlopen(base+"/analytics",timeout=30) as response:
    records = json.load(response)["records"]
existing = Counter(profile_key(row["profile"]) for row in records if row["demo"])
added = 0
for profile in profiles:
    key = profile_key(profile)
    if existing[key]:
        existing[key] -= 1
        continue
    body=json.dumps({"profile":profile,"demo":True}).encode()
    request=urllib.request.Request(base+"/predict",data=body,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(request,timeout=30) as response:
        result=json.load(response)
    if result["student_id"] is None:
        raise SystemExit("Use the local API to save demo predictions.")
    added += 1
print(f"Added {added} sample predictions.")

