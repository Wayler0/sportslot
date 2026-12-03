"""Fixture and table data: football-data.org (real) or a built-in demo set."""
import json
import os
import random
import time
import urllib.request
from datetime import datetime, timedelta, timezone

API = "https://api.football-data.org/v4"
RATE_DELAY = 6.5  # free tier: 10 requests per minute


class FootballData:
    def __init__(self, token):
        self.token = token
        self._last = 0.0

    def get(self, path):
        wait = RATE_DELAY - (time.time() - self._last)
        if wait > 0:
            time.sleep(wait)
        req = urllib.request.Request(API + path, headers={"X-Auth-Token": self.token})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        finally:
            self._last = time.time()

    def tables(self, comp):
        """Return (home_table, away_table) as {team: (played, gf, ga)}."""
        data = self.get(f"/competitions/{comp}/standings")
        out = {"HOME": {}, "AWAY": {}, "TOTAL": {}}
        for block in data.get("standings", []):
            kind = block.get("type")
            if kind not in out:
                continue
            for row in block.get("table", []):
                name = row["team"]["name"]
                prev = out[kind].get(name, (0, 0, 0))
                out[kind][name] = (prev[0] + row["playedGames"], prev[1] + row["goalsFor"],
                                   prev[2] + row["goalsAgainst"])
        if out["HOME"] and out["AWAY"]:
            return out["HOME"], out["AWAY"]
        # Free tier only returns the overall table: the model adds home advantage itself.
        return out["TOTAL"], out["TOTAL"]

    def matches(self, comps, date_from, date_to):
        data = self.get(f"/matches?competitions={','.join(comps)}"
                        f"&dateFrom={date_from}&dateTo={date_to}")
        return [{
            "id": m["id"],
            "utc": m["utcDate"],
            "status": m["status"],
            "comp_code": m["competition"]["code"],
            "comp_name": m["competition"]["name"],
            "home": m["homeTeam"]["name"],
            "away": m["awayTeam"]["name"],
            "home_short": m["homeTeam"].get("shortName") or m["homeTeam"]["name"],
            "away_short": m["awayTeam"].get("shortName") or m["awayTeam"]["name"],
            "ft": [m["score"]["fullTime"]["home"], m["score"]["fullTime"]["away"]],
        } for m in data.get("matches", []) if m["homeTeam"].get("name") and m["awayTeam"].get("name")]


def live_source(comps, days_ahead):
    token = os.environ.get("FOOTBALL_DATA_API_KEY")
    if not token:
        return None
    fd = FootballData(token)
    today = datetime.now(timezone.utc).date()
    matches = fd.matches(comps, (today - timedelta(days=3)).isoformat(),
                         (today + timedelta(days=days_ahead)).isoformat())
    needed = sorted({m["comp_code"] for m in matches if m["status"] in ("SCHEDULED", "TIMED")})
    tables = {}
    for comp in needed:
        try:
            tables[comp] = fd.tables(comp)
        except Exception as e:  # one bad competition should not stop the build
            print(f"warning: standings for {comp} failed: {e}")
    return matches, tables


DEMO_TEAMS = ["Arsenal FC", "Chelsea FC", "Liverpool FC", "Manchester City FC",
              "Manchester United FC", "Tottenham Hotspur FC", "Newcastle United FC",
              "Aston Villa FC", "Brighton & Hove Albion FC", "West Ham United FC"]


def demo_source(days_ahead):
    rng = random.Random(42)
    home, away = {}, {}
    for t in DEMO_TEAMS:
        q = rng.uniform(0.7, 1.4)
        home[t] = (7, round(7 * 1.5 * q), round(7 * 1.1 / q))
        away[t] = (7, round(7 * 1.1 * q), round(7 * 1.5 / q))
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    teams = DEMO_TEAMS[:]
    rng.shuffle(teams)
    matches = []
    for n in range(5):
        h, a = teams[2 * n], teams[2 * n + 1]
        kickoff = now + timedelta(days=n % (days_ahead + 1), hours=3 + n)
        matches.append({"id": 900000 + n, "utc": kickoff.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        "status": "TIMED", "comp_code": "PL", "comp_name": "Premier League",
                        "home": h, "away": a, "ft": [None, None]})
    return matches, {"PL": (home, away)}
