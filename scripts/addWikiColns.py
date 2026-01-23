import csv
from pathlib import Path

#paths 
inPath = Path(__file__).resolve().parent.parent / "data" / "ratingsWithFullLBUrl.csv"
outPath = Path(__file__).resolve().parent.parent / "data" / "ratingsWithWikiRatings.csv"

with open(inPath, "r", encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    fieldnames = list(reader.fieldnames)

#add new colns
newCols = ["WikipediaUrl", "RTRating", "MetacriticRating"]
for col in newCols:
    if col not in fieldnames:
        fieldnames.append(col)

#init new colns
for row in rows:
    row["WikipediaUrl"] = ""
    row["RTRating"] = ""
    row["MetacriticRating"] = ""

#write new CSV
with open(outPath, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)

print("created:", outPath)