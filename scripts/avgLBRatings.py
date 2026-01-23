import csv
import json
import random
import re
import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup

import webbrowser
import pyperclip
import subprocess

# path to data file 
dataPath = Path(__file__).resolve().parent.parent / "data" / "ratingsWithFullLBUrl.csv"


## test just prints out 10 movie names
# with open(dataPath, "r", encoding="utf-8", newline="") as f:
#     reader = csv.DictReader(f)

#     for i, row in enumerate(reader):
#         print(row["Name"])
#         if i == 9:
#             break

## singular fetch for average rating

with open(dataPath, "r", encoding = "utf-8", newline="") as f:
    reader = csv.DictReader(f)
    firstRow = next(reader)

filmName = firstRow["Name"]
filmUrl = firstRow["Full LB URL"]
webbrowser.open(filmUrl)

time.sleep(2)

subprocess.run([
    "osascript",
    "-e", 'tell application "Brave Browser" to activate',
    "-e", 'tell application "System Events" to keystroke "u" using {command down, option down}' ,
    "-e", 'tell application "System Events" to keystroke "f" using {command down}' 
])
