"""Supplement first qualifier results with public FIRST event reports."""
import time
from urllib.error import URLError
from urllib.request import Request, urlopen

from html_tables import Tables


def parse_report(html):
    teams = {}
    for table in Tables(html).tables:
        if not table:
            continue
        if table[0][:3] == ["Alliance", "Captain", "Round 1"]:
            for row in table[1:]:
                if len(row) < 3 or not row[0].startswith("Alliance Seed "):
                    continue
                seed = row[0].split()[-1]
                for cell, role in zip(row[1:], ("captain", "pick", "2nd pick")):
                    number = cell.split(" ")[0]
                    if number.isdigit():
                        teams[number] = {"alliance": f"A{seed} {role}"}
        elif table[0] == ["Rank", "Team Number", "Team Name", "Total Pts", "Judging",
                          "Playoff", "Selection", "Qualification", "# Advanced"]:
            rows = [row for row in table[1:] if len(row) == 9 and row[1].isdigit()]
            advanced = sum(row[-1].isdigit() for row in rows)
            for place, number, _, points, _, playoff, _, _, status in rows:
                teams[number] = {"place": place, "points": points, "field": len(rows),
                                 "advanced": status.isdigit() if advanced else None, "slots": advanced,
                                 "playoff": {"40": "Winner", "20": "Finalist", "10": "3rd",
                                             "5": "4th"}.get(playoff)}
    return teams


def add_reports(ratings, season):
    reports = {}
    for number, rating in ratings.items():
        first = next((q for q in rating["qualifiers"] if q["season"] == season), None)
        if not first:
            continue
        for path in ("advancementpoints", "playoffs"):
            url = f"{first['url']}/{path}"
            if url not in reports:
                time.sleep(0.5)
                request = Request(url, headers={"User-Agent": "Eclipse30618-Qualifiers/1.0 (+https://eclipse30618.com/qualifiers/)"})
                try:
                    with urlopen(request, timeout=20) as response:
                        reports[url] = parse_report(response.read().decode("utf-8"))
                except (URLError, TimeoutError) as error:
                    print(f"Optional FIRST report unavailable: {url} ({error})")
                    reports[url] = {}
            first.update(reports[url].get(number, {}))
