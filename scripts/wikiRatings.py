import csv
from pathlib import Path

import requests
from bs4 import BeautifulSoup
import re

dataPath = Path(__file__).resolve().parent.parent / "data" / "ratingsWithFullLBUrl.csv"

#get a row just for testing
with open(dataPath, "r", encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    rows = list(reader) # SHOULD REMOVE FOR HUGE CSVs

row = rows[3]
name = row["Name"]
year = row["Year"]
year = str(year).strip()
year = year.split(".")[0]

# function to get the top result of a query
def wikiSearchTopResult(query: str) -> str | None:
    params ={
        "action": "query",
        "list": "search",
        "srsearch": query,
        "srlimit": 1,
        "format": "json",
    }

    resp = requests.get(
        "https://en.wikipedia.org/w/api.php",
        params=params,
        headers = {
            "User-Agent": "wikiMovieScraper/0.1 (personal project)"
        },
        timeout=20,
    )
    resp.raise_for_status()

    data = resp.json()
    hits = data.get("query", {}).get("search", [])
    if not hits:
        return None
    
    return hits[0]["title"]

# function to get from the wiki page and find paragraph with ratings
def findRottenRatingParagraph(soup: BeautifulSoup) -> str | None:
    content = soup.find("div", id="mw-content-text")
    if not content:
        print("counldnt find mw-content-text")
        return None
    for p in content.find_all("p"):
        text = p.get_text(" ", strip = True)
        if "Rotten Tomatoes" in text:
            return text
    print("no paragraph mentioning rotten tomatoes found")
    return None

#function to parse the rating from the whole paragraph
import re

def parseCriticScores(paragraph: str) -> dict:
    """
    Parse Rotten Tomatoes average (/10) and Metacritic score (/100)
    from a critical reception paragraph.

    Returns:
        {
            "rtAvg": float | None,
            "metacritic": int | None
        }
    """
    t = re.sub(r"\[\d+\]", "", paragraph)
    t = re.sub(r"\s+", " ", t).strip()

    # Rotten Tomatoes average rating: e.g. 8.2/10
    rtAvg = None
    m = re.search(r"(\d+(?:\.\d+)?)\s*/\s*10", t)
    if m:
        rtAvg = float(m.group(1))

    # Metacritic score: e.g. 78 out of 100
    metacritic = None
    m = re.search(r"(\d{1,3})\s*out of\s*100", t, flags=re.IGNORECASE)
    if m:
        metacritic = int(m.group(1))

    return {
        "rtAvg": rtAvg,
        "metacritic": metacritic,
    }



#adding ratings to the csv 
dataPath = Path(__file__).resolve().parent.parent / "data" / "ratingsWithWikiRatings.csv"

with open(dataPath, "r", encoding="utf-8", newline="") as f:
    reader = csv.DictReader(f)
    rows = list(reader)
    fieldnames = reader.fieldnames

#loop to get ratings from wiki pages
for i, row in enumerate(rows):
    name = row["Name"]
    year = str(row["Year"]).split(".")[0]

    print(f"\n[{i}] {name} ({year})")

    query = f"{name} ({year} film)"
    title = wikiSearchTopResult(query)

    if not title:
        print("no wiki results")
        continue

    wikiUrl = "https://en.wikipedia.org/wiki/" + title.replace(" ", "_")
    row["WikipediaUrl"] = wikiUrl
    print(" wiki:", wikiUrl)

    #fetch wiki page
    resp = requests.get(
        wikiUrl,
        headers={"User-Agent": "wikiMovieScraper/0.1 (personal project)"},
        timeout=20,
    )
    resp.raise_for_status()

    soup = BeautifulSoup(resp.text, "html.parser")

    #scrap for ratings
    paragraph = findRottenRatingParagraph(soup)
    if not paragraph:
        print("no RT paragraph found")
        continue

    scores = parseCriticScores(paragraph)

    row["RTRating"] = scores["rtAvg"]
    row["MetacriticRating"] = scores["metacritic"]

    #print(" RT avg", scores["rtAvg"])
    #print(" Meta:", scores["metacritic"])

#write new rows to our csv
with open(dataPath, "w", encoding="utf-8", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(rows)



# #testing top result get
# query = f"{name} ({year} film)"
# title = wikiSearchTopResult(query)

# print("query:", query)
# print("top wikipedia title:", title)

# if title:
#     wikiUrl = "https://en.wikipedia.org/wiki/" + title.replace(" ", "_")
#     print("wiki url:", wikiUrl)


# #testing ability to get ratings from wikipage
# resp = requests.get(
#     wikiUrl,
#     headers={"User-Agent": "wikiMovieScraper/0.1 (personal project)"},
#     timeout=20,
# )
# resp.raise_for_status()

# soup = BeautifulSoup(resp.text, "html.parser")

# #get paragraph that has rating 
# rtParagraph = findRottenRatingParagraph(soup)
# # print("RT paragraph:")
# # print(rtParagraph)

# #parse the rating
# avgRt = parseCriticScores(rtParagraph)
# print("RT average rating (/10)", avgRt)
