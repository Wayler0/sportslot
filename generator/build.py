"""Build the static site: fetch fixtures, predict, grade past tips, write HTML to dist/.

Usage:  python3 generator/build.py            (live data if FOOTBALL_DATA_API_KEY is set, else demo)
        python3 generator/build.py --demo     (force demo data)
"""
import json
import os
import re
import shutil
import unicodedata
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).parent))
import data  # noqa: E402
import model  # noqa: E402
import pages  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def slugify(text):
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")  # München -> munchen


def match_slug(m, tz):
    day = datetime.fromisoformat(m["utc"].replace("Z", "+00:00")).astimezone(tz).date()
    return f"{slugify(m['home'])}-vs-{slugify(m['away'])}-prediction-{day.isoformat()}"


def update_history(history, matches, tables, tz):
    now = datetime.now(timezone.utc)
    for m in matches:
        key = str(m["id"])
        kickoff = datetime.fromisoformat(m["utc"].replace("Z", "+00:00"))
        rec = history.get(key)

        # New or still-open prediction: (re)compute until kickoff so it uses the latest tables.
        if m["status"] in ("SCHEDULED", "TIMED") and kickoff > now and m["comp_code"] in tables:
            strengths, avgs = model.team_strengths(*tables[m["comp_code"]])
            pred = model.predict(m["home"], m["away"], strengths, avgs)
            history[key] = {**{k: m[k] for k in ("utc", "comp_code", "comp_name", "home", "away")},
                            "home_short": m.get("home_short"), "away_short": m.get("away_short"),
                            "slug": match_slug(m, tz), **pred,
                            "made_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                            "outcome": "pending", "ft": None}
            continue

        if not rec or rec["outcome"] != "pending":
            continue
        if m["status"] == "FINISHED" and None not in m["ft"]:
            hg, ag = m["ft"]
            rec["ft"] = [hg, ag]
            rec["outcome"] = "won" if model.grade(rec["tip"]["code"], hg, ag) else "lost"
        elif m["status"] in ("POSTPONED", "CANCELLED", "SUSPENDED", "AWARDED"):
            rec["outcome"] = "void"


def load_dotenv():
    """Read KEY=VALUE lines from .env (local runs); real env vars win (GitHub Actions)."""
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def main():
    load_dotenv()
    cfg = json.loads((ROOT / "config.json").read_text())
    tz = ZoneInfo(cfg["timezone"])
    demo = "--demo" in sys.argv
    src = None if demo else data.live_source(cfg["competitions"], cfg["days_ahead"])
    if src is None:
        demo = True
        src = data.demo_source(cfg["days_ahead"])
        print("DEMO MODE: no FOOTBALL_DATA_API_KEY set, using sample fixtures")
    matches, tables = src

    hist_path = ROOT / "data" / ("demo_predictions.json" if demo else "predictions.json")
    hist_path.parent.mkdir(exist_ok=True)
    history = json.loads(hist_path.read_text()) if hist_path.exists() else {}
    update_history(history, matches, tables, tz)
    hist_path.write_text(json.dumps(history, indent=1, sort_keys=True))

    if DIST.exists():
        shutil.rmtree(DIST)
    DIST.mkdir()
    site = pages.Site(cfg, tz, demo)
    preds = sorted(history.values(), key=lambda p: p["utc"])
    written = site.write_all(DIST, preds)
    n_pending = sum(p["outcome"] == "pending" for p in preds)
    print(f"built {written} pages into {DIST} ({len(preds)} predictions, {n_pending} upcoming)")


if __name__ == "__main__":
    main()
