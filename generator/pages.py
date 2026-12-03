"""HTML rendering for every page of the site."""
import hashlib
import json
from collections import OrderedDict
from datetime import datetime, timedelta, timezone
from html import escape as e

CSS = """
:root{--bg:#0b0f2e;--card:#151b4a;--line:#2a3270;--text:#f4f6ff;--muted:#a9b2e6;
--green:#c6ff1a;--orange:#ff6a2b;--pink:#ff2e88;--cyan:#2be4ff;--red:#ff4d5e;--gold:#ffc61a;
--grad:linear-gradient(90deg,#ff6a2b,#ff2e88)}
*{box-sizing:border-box}
body{margin:0;font:16px/1.55 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:var(--text);
background:radial-gradient(1200px 500px at 85% -10%,#3b1d6e 0,transparent 60%),
radial-gradient(900px 400px at -10% 10%,#0f3d6e 0,transparent 60%),var(--bg);background-attachment:fixed}
a{color:var(--cyan)}
header{background:var(--grad);box-shadow:0 4px 24px rgba(255,46,136,.35)}
.wrap{max-width:960px;margin:0 auto;padding:0 16px}
.nav{display:flex;align-items:center;gap:18px;flex-wrap:wrap;padding-top:14px;padding-bottom:14px}
.brand{font-weight:900;font-size:1.55rem;color:#fff;text-decoration:none;margin-right:auto;letter-spacing:-.02em;font-style:italic}
.brand span{color:var(--bg);background:var(--green);padding:0 8px;margin-left:3px;border-radius:6px;font-style:normal}
.nav a.l{color:#fff;text-decoration:none;font-weight:600;opacity:.9}.nav a.l:hover{opacity:1;text-decoration:underline}
.age{background:var(--bg);color:var(--green);font-size:.75rem;font-weight:800;padding:3px 8px;border-radius:5px}
.demo{background:var(--gold);color:#111;text-align:center;padding:6px;font-weight:700}
main{padding:28px 0 40px}
h1{font-size:2rem;line-height:1.2;margin:.2em 0 .4em;font-weight:900;letter-spacing:-.02em}
h2{font-size:1rem;margin:1.8em 0 .7em;color:var(--green);text-transform:uppercase;letter-spacing:.08em;
display:flex;align-items:center;gap:10px}
h2:after{content:"";flex:1;height:2px;background:linear-gradient(90deg,var(--line),transparent)}
.lead{color:var(--muted);margin-top:0}
.stats{display:flex;gap:12px;flex-wrap:wrap;margin:18px 0}
.stat{background:var(--card);border:1px solid var(--line);border-top:4px solid var(--green);border-radius:12px;padding:12px 18px;min-width:150px}
.stat:nth-child(2){border-top-color:var(--orange)}.stat:nth-child(3){border-top-color:var(--cyan)}
.stat b{display:block;font-size:1.7rem;font-weight:900}.stat small{color:var(--muted)}
table{width:100%;border-collapse:collapse;background:var(--card);border-radius:12px;overflow:hidden;border:1px solid var(--line)}
th,td{padding:11px 12px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}
th{background:#1e2660;color:var(--muted);font-weight:700;font-size:.8rem;text-transform:uppercase;letter-spacing:.05em}
tr:last-child td{border-bottom:0}
tr:hover td{background:#1b2259}
td a{color:var(--text);font-weight:600;text-decoration:none}td a:hover{color:var(--cyan)}
td.t{white-space:nowrap;color:var(--cyan);font-weight:700}
.comp{display:block;font-size:.78rem;color:var(--muted)}
.tip{font-weight:800;color:var(--orange)}
.conf{display:inline-block;min-width:50px;text-align:center;border-radius:20px;padding:2px 8px;font-weight:800;background:var(--green);color:var(--bg)}
.won{color:var(--green);font-weight:800}.lost{color:var(--red);font-weight:800}.void,.pending{color:var(--muted)}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin:18px 0}
.books{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px}
.book{background:linear-gradient(160deg,#222a6b,#151b4a);border:1px solid var(--line);border-radius:12px;padding:16px;text-align:center}
.book b{font-size:1.15rem}
.btn{display:inline-block;background:var(--green);color:var(--bg);font-weight:800;text-decoration:none;padding:10px 18px;border-radius:30px;margin-top:10px;transition:transform .15s,box-shadow .15s}
.btn:hover{transform:translateY(-2px);box-shadow:0 6px 18px rgba(198,255,26,.35)}
.btn.alt{background:var(--grad);color:#fff}
.bar{height:8px;background:#0b0f2e;border-radius:4px;overflow:hidden}.bar i{display:block;height:100%;background:linear-gradient(90deg,var(--cyan),var(--green))}
.grid3{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;text-align:center}
.big{font-size:1.6rem;font-weight:900;color:var(--green)}
.note{font-size:.85rem;color:var(--muted)}
footer{border-top:1px solid var(--line);padding:24px 0;color:var(--muted);font-size:.85rem}
.links{display:flex;gap:18px}
.card.tg{display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap}
.card.tg .btn{margin-top:0}
@media(max-width:640px){
body{font-size:15px}
.wrap{padding:0 14px}
.nav{gap:8px 12px;padding-top:10px;padding-bottom:0}
.brand{font-size:1.3rem}
.links{order:3;width:100%;gap:4px;overflow-x:auto;scrollbar-width:none;margin:0 -14px;padding:0 14px 8px}
.links::-webkit-scrollbar{display:none}
.links a.l{white-space:nowrap;font-size:.9rem;padding:5px 11px;border-radius:20px;background:rgba(0,0,0,.18);text-decoration:none!important}
main{padding:18px 0 32px}
h1{font-size:1.4rem}
h2{font-size:.85rem;margin:1.5em 0 .6em}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}
.stat{min-width:0;padding:9px 10px}
.stat b{font-size:1.25rem}.stat small{font-size:.7rem;line-height:1.3;display:block}
table.tips,table.tips tbody{display:block}
table.tips tr:first-child{display:none}
table.tips tr{display:grid;grid-template-columns:46px 1fr auto;column-gap:10px;row-gap:2px;padding:11px 12px;border-bottom:1px solid var(--line)}
table.tips tr:last-child{border-bottom:0}
table.tips td{padding:0;border:0}
table.tips td:nth-child(1){grid-column:1;grid-row:1/span 2;font-size:.9rem}
table.tips td:nth-child(2){grid-column:2;grid-row:1}
table.tips td:nth-child(3){grid-column:2;grid-row:2;font-size:.92rem}
table.tips td:nth-child(4){grid-column:3;grid-row:1;text-align:right}
table.tips td:nth-child(5){grid-column:3;grid-row:2;text-align:right;font-weight:700}
table.tips td:nth-child(6){grid-column:2;grid-row:3;font-size:.85rem}
th,td{padding:8px}
.card{padding:14px;border-radius:12px}
.grid3{gap:6px}.big{font-size:1.15rem;line-height:1.3}
.books{grid-template-columns:1fr;gap:8px}
.book{display:grid;grid-template-columns:1fr auto;align-items:center;text-align:left;padding:10px 12px;column-gap:10px}
.book .btn{grid-column:2;grid-row:1/span 2;margin:0;padding:8px 14px;font-size:.9rem}
.card.tg .btn{width:100%;text-align:center}
footer{font-size:.8rem}
}
"""

MARKET_ORDER = [("1", "Home win"), ("X", "Draw"), ("2", "Away win"), ("O25", "Over 2.5 goals"),
                ("U25", "Under 2.5 goals")]


def pct(p):
    return f"{round(p * 100)}%"


def fair_odds(p):
    return f"{1 / p:.2f}" if p > 0 else "–"


def configured(value):
    """False for config values still holding a placeholder, so they never reach the live site."""
    v = str(value or "")
    return bool(v) and "REPLACE" not in v and "example.com" not in v and "XXXX" not in v


def short(p, side):
    return p.get(f"{side}_short") or p[side]


FAVICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
           "%3Crect width='64' height='64' rx='14' fill='%23ff2e88'/%3E%3Ctext x='32' y='45' "
           "font-family='Arial' font-weight='900' font-size='38' text-anchor='middle' "
           "fill='%23c6ff1a'%3ES%3C/text%3E%3C/svg%3E")


class Site:
    def __init__(self, cfg, tz, demo):
        self.cfg, self.tz, self.demo = cfg, tz, demo
        self.base = cfg["base_url"].rstrip("/")
        self.urls = []
        self.books = [b for b in cfg["bookmakers"] if configured(b["url"])]
        v = cfg["vip"]
        self.vip_ready = configured(v["mpesa_till"]) and (configured(v["telegram_contact"])
                                                          or configured(v["whatsapp_number"]))
        self.css_version = hashlib.md5(CSS.encode()).hexdigest()[:8]  # bust phone caches on change

    # ---------- helpers ----------
    def local(self, utc):
        return datetime.fromisoformat(utc.replace("Z", "+00:00")).astimezone(self.tz)

    def stats(self, preds, days=None):
        cutoff = datetime.now(timezone.utc) - timedelta(days=days) if days else None
        graded = [p for p in preds if p["outcome"] in ("won", "lost")
                  and (not cutoff or self.local(p["utc"]) >= cutoff)]
        won = sum(p["outcome"] == "won" for p in graded)
        return won, len(graded)

    def layout(self, path, title, desc, body, jsonld=None):
        c = self.cfg
        name = e(c["site_name"])
        caps = [i for i, ch in enumerate(name) if ch.isupper()]
        cut = caps[-1] if len(caps) > 1 else len(name)  # "SportSlot" -> Sport + <span>Slot</span>
        brand = name[:cut] + (f"<span>{name[cut:]}</span>" if cut < len(name) else "")
        ld = f'<script type="application/ld+json">{json.dumps(jsonld)}</script>' if jsonld else ""
        demo = ('<div class="demo">DEMO DATA. Sample fixtures only, not real predictions. '
                'Set FOOTBALL_DATA_API_KEY to go live.</div>') if self.demo else ""
        self.urls.append(path)
        vip_link = '<a class="l" href="/vip/">VIP</a>' if self.vip_ready else ""
        affiliate_note = ("<p>Some links are affiliate links: we may earn a commission if you sign up, "
                          "at no cost to you.</p>") if self.books else ""
        return f"""<!DOCTYPE html>
<html lang="en-KE"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{self.base}{path}"><link rel="stylesheet" href="/style.css?v={self.css_version}">
<link rel="icon" href="{FAVICON}"><meta name="theme-color" content="#ff4a5c">
<meta property="og:type" content="website"><meta property="og:site_name" content="{name}">
<meta property="og:url" content="{self.base}{path}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
{ld}</head><body>{demo}
<header><div class="wrap nav"><a class="brand" href="/">{brand}</a>
<nav class="links"><a class="l" href="/">Today's tips</a><a class="l" href="/results/">Results</a>
{vip_link}<a class="l" href="/about/">How it works</a></nav><span class="age">18+</span></div></header>
<main class="wrap">{body}</main>
<footer><div class="wrap">
<p><b>18+ only. Betting involves risk. No prediction is guaranteed.</b> Our tips are statistical estimates and they lose
often. Our full record, wins and losses, is published on the <a href="/results/">results page</a>.
Only bet what you can afford to lose, and only with bookmakers licensed by the
Betting Control and Licensing Board (BCLB). <a href="/responsible-gambling/">Responsible gambling help</a>.</p>
{affiliate_note}
<p>&copy; {datetime.now().year} {name}</p></div></footer></body></html>"""

    def write(self, dist, path, html):
        target = dist / path.strip("/") / "index.html" if path != "/" else dist / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(html)

    def bookmakers_block(self, heading="Bet with a BCLB-licensed bookmaker"):
        if not self.books:
            return ""
        items = "".join(
            f'<div class="book"><b>{e(b["name"])}</b><div class="note">{e(b["offer"])}</div>'
            f'<a class="btn" href="{e(b["url"])}" rel="sponsored nofollow noopener" target="_blank">'
            f'Join {e(b["name"])}</a></div>' for b in self.books)
        return (f'<div class="card"><h2 style="margin-top:0">{e(heading)}</h2>'
                f'<div class="books">{items}</div><p class="note">18+. T&Cs apply. '
                f'Affiliate links: we may earn a commission.</p></div>')

    def telegram_block(self):
        if not configured(self.cfg["telegram_channel"]):
            return ""
        return (f'<div class="card tg"><b>Get free tips on Telegram every morning.</b> '
                f'<a class="btn alt" href="{e(self.cfg["telegram_channel"])}" rel="noopener" '
                f'target="_blank">Join the free channel</a></div>')

    def tips_table(self, preds, show_result=False):
        rows = []
        for p in preds:
            t = self.local(p["utc"])
            res = ""
            if show_result:
                score = f'{p["ft"][0]}–{p["ft"][1]}' if p["ft"] else "–"
                res = f'<td>{score}</td><td class="{p["outcome"]}">{p["outcome"].upper()}</td>'
            rows.append(
                f'<tr><td class="t">{t:%H:%M}</td>'
                f'<td><a href="/predictions/{p["slug"]}/">{e(short(p, "home"))} vs {e(short(p, "away"))}</a>'
                f'<span class="comp">{e(p["comp_name"])}</span></td>'
                f'<td class="tip">{e(p["tip"]["label"])}</td>'
                f'<td><span class="conf">{pct(p["tip"]["prob"])}</span></td>{res}</tr>')
        head = "<th>Score</th><th>Result</th>" if show_result else ""
        return (f'<table class="tips"><tr><th>EAT</th><th>Match</th><th>Tip</th><th>Model</th>{head}</tr>'
                f'{"".join(rows)}</table>')

    def by_day(self, preds):
        days = OrderedDict()
        for p in preds:
            days.setdefault(self.local(p["utc"]).date(), []).append(p)
        return days

    # ---------- pages ----------
    def home(self, preds):
        now = datetime.now(timezone.utc)
        upcoming = [p for p in preds if p["outcome"] == "pending" and self.local(p["utc"]) > now]
        w30, n30 = self.stats(preds, 30)
        wa, na = self.stats(preds)
        rate30 = f"{round(100 * w30 / n30)}%" if n30 else "–"
        rate_all = f"{round(100 * wa / na)}%" if na else "–"
        sections = []
        today = datetime.now(self.tz).date()
        for day, ps in self.by_day(upcoming).items():
            label = ("Today" if day == today else "Tomorrow" if day == today + timedelta(days=1)
                     else f"{day:%A}") + f", {day:%d %B %Y}"
            sections.append(f"<h2>{label}</h2>{self.tips_table(ps)}")
        if not sections:
            sections.append('<div class="card">No fixtures in the next few days. Check back soon.</div>')
        body = f"""<h1>Football Predictions &amp; Betting Tips for Today</h1>
<p class="lead">{e(self.cfg["tagline"])}. Every tip comes from a statistical model, and every result, win
or loss, is recorded on our <a href="/results/">results page</a>.</p>
<div class="stats">
<div class="stat"><b>{rate30}</b><small>Win rate, last 30 days ({w30}/{n30})</small></div>
<div class="stat"><b>{rate_all}</b><small>All-time win rate ({wa}/{na})</small></div>
<div class="stat"><b>{len(upcoming)}</b><small>Upcoming tips</small></div></div>
{sections[0]}{self.bookmakers_block()}{"".join(sections[1:])}{self.telegram_block()}"""
        return self.layout("/", f"Football Predictions Today – Betting Tips Kenya | {self.cfg['site_name']}",
                           "Free football predictions and betting tips for today's matches: Premier League, "
                           "La Liga, Serie A, Champions League and more. Transparent results.", body)

    def analysis(self, p):
        h, a = short(p, "home"), short(p, "away")
        xh, xa = p["xg"]
        pr = p["probs"]
        fav = h if pr["1"] > pr["2"] else a
        gap = abs(pr["1"] - pr["2"])
        lines = [f"Our model expects {e(h)} to score about {xh} goals and {e(a)} about {xa}, "
                 f"based on each side's scoring and conceding record this season, adjusted for home advantage."]
        if gap < 0.1:
            lines.append("The two sides look closely matched, so the 1X2 market is risky here.")
        else:
            lines.append(f"{e(fav)} {'are clear favourites' if gap > 0.3 else 'have the edge'}, "
                         f"winning in {pct(max(pr['1'], pr['2']))} of our simulations.")
        goals = xh + xa
        lines.append(f"With around {goals:.1f} total goals expected, over 2.5 goals lands "
                     f"{pct(pr['O25'])} of the time and under 2.5 {pct(pr['U25'])}. A draw comes up "
                     f"{pct(pr['X'])} of the time.")
        lines.append(f"The single most likely scoreline is {p['likely_score'][0]}–{p['likely_score'][1]}.")
        return " ".join(lines)

    def match(self, p):
        t = self.local(p["utc"])
        h, a = e(p["home"]), e(p["away"])
        pr = p["probs"]
        rows = "".join(
            f'<tr><td>{label}</td><td>{pct(pr[k])}<div class="bar"><i style="width:{pct(pr[k])}"></i></div></td>'
            f'<td>{fair_odds(pr[k])}</td></tr>' for k, label in MARKET_ORDER)
        if p["outcome"] == "pending":
            status = ""
        else:
            score = f'{p["ft"][0]}–{p["ft"][1]}' if p["ft"] else "n/a"
            status = (f'<div class="card">Full time: <b>{score}</b>. Our tip '
                      f'<span class="{p["outcome"]}">{p["outcome"].upper()}</span>.</div>')
        body = f"""<p class="note">{e(p["comp_name"])} · {t:%A %d %B %Y, %H:%M} EAT</p>
<h1>{h} vs {a} Prediction, Tips &amp; Odds</h1>{status}
<div class="card"><div class="grid3">
<div><div class="note">Our tip</div><div class="big">{e(p["tip"]["label"])}</div></div>
<div><div class="note">Model probability</div><div class="big">{pct(p["tip"]["prob"])}</div></div>
<div><div class="note">Fair odds</div><div class="big">{fair_odds(p["tip"]["prob"])}</div></div></div>
<p class="note">Only bet if your bookmaker's odds are higher than the fair odds. That is where the value is.</p></div>
<h2>Match analysis</h2><p>{self.analysis(p)}</p>
{self.bookmakers_block(f"Bet on {p['home']} vs {p['away']}")}
<h2>All market probabilities</h2>
<table><tr><th>Market</th><th>Probability</th><th>Fair odds</th></tr>{rows}</table>
<p class="note">Expected goals: {h} {p["xg"][0]} – {p["xg"][1]} {a}. Probabilities come from a Poisson model
of each team's attack and defence this season, with a home-advantage adjustment. They are estimates, not certainties.</p>
{self.telegram_block()}"""
        jsonld = {"@context": "https://schema.org", "@type": "SportsEvent",
                  "name": f"{p['home']} vs {p['away']}", "startDate": t.isoformat(),
                  "sport": "Football", "location": {"@type": "Place", "name": f"{p['home']} home ground"},
                  "homeTeam": {"@type": "SportsTeam", "name": p["home"]},
                  "awayTeam": {"@type": "SportsTeam", "name": p["away"]},
                  "eventStatus": "https://schema.org/EventScheduled"}
        return self.layout(f"/predictions/{p['slug']}/",
                           f"{p['home']} vs {p['away']} Prediction & Betting Tips – {t:%d %b %Y}",
                           f"{p['home']} vs {p['away']} prediction ({p['comp_name']}, {t:%d %B %Y}): our tip is "
                           f"{p['tip']['label']} ({pct(p['tip']['prob'])}). Odds, analysis and probabilities.",
                           body, jsonld)

    def results(self, preds):
        done = [p for p in preds if p["outcome"] in ("won", "lost", "void")]
        wa, na = self.stats(preds)
        w30, n30 = self.stats(preds, 30)
        w7, n7 = self.stats(preds, 7)
        rate = lambda w, n: f"{round(100 * w / n)}%" if n else "–"  # noqa: E731
        sections = [f"<h2>{d:%A %d %B %Y}</h2>{self.tips_table(ps, True)}"
                    for d, ps in reversed(self.by_day(done).items())]
        body = f"""<h1>Our Results: Every Tip, Won or Lost</h1>
<p class="lead">We never delete losing tips. This is our complete record since launch.</p>
<div class="stats"><div class="stat"><b>{rate(w7, n7)}</b><small>Last 7 days ({w7}/{n7})</small></div>
<div class="stat"><b>{rate(w30, n30)}</b><small>Last 30 days ({w30}/{n30})</small></div>
<div class="stat"><b>{rate(wa, na)}</b><small>All time ({wa}/{na})</small></div></div>
{"".join(sections) or '<div class="card">No finished matches yet. Results appear here after full time.</div>'}"""
        return self.layout("/results/", f"Prediction Results & Win Rate | {self.cfg['site_name']}",
                           "Full record of our football predictions: every win and every loss.", body)

    def vip(self, preds):
        v = self.cfg["vip"]
        w30, n30 = self.stats(preds, 30)
        record = f"{w30} won from {n30} tips in the last 30 days" if n30 else "our record starts this month"
        body = f"""<h1>VIP Tips</h1>
<p class="lead">Extra picks with full analysis, sent to a private Telegram channel before kickoff.</p>
<div class="card"><div class="grid3">
<div><div class="note">Weekly</div><div class="big">KSh {v["weekly_price_kes"]:,}</div></div>
<div><div class="note">Monthly</div><div class="big">KSh {v["monthly_price_kes"]:,}</div></div>
<div><div class="note">Delivery</div><div class="big">Telegram</div></div></div></div>
<h2>How to join</h2>
<ol><li>Go to M-Pesa, then <b>Lipa na M-Pesa → Buy Goods</b>, Till number <b>{e(v["mpesa_till"])}</b>.</li>
<li>Pay KSh {v["weekly_price_kes"]} (weekly) or KSh {v["monthly_price_kes"]} (monthly).</li>
<li>Send the M-Pesa confirmation code to us on <a href="{e(v["telegram_contact"])}">Telegram</a> or
WhatsApp <b>+{e(v["whatsapp_number"])}</b>.</li>
<li>We add you to the VIP channel, usually within 30 minutes (8am–10pm EAT).</li></ol>
<div class="card"><b>Be clear on what you're buying:</b> VIP tips come from the same model as our free tips,
with more matches and deeper analysis. They are <b>not guaranteed</b> and some will lose. Anyone selling
"fixed matches" or "100% sure" tips is running a scam. Our public record: {record}
(<a href="/results/">see every result</a>). 18+ only.</div>"""
        return self.layout("/vip/", f"VIP Football Tips – Pay with M-Pesa | {self.cfg['site_name']}",
                           "Join our VIP football tips channel. Weekly or monthly, pay via M-Pesa.", body)

    def about(self):
        body = """<h1>How Our Predictions Work</h1>
<p>Every tip on this site comes from a statistical model. No tip is a guess, and none relies on "inside information".</p>
<ol><li>We pull each league's table: games played, goals scored and goals conceded.</li>
<li>From these we rate each team's attack and defence against the league average, then give the home side a home-advantage boost.
Teams with few games are pulled toward the average so a lucky start doesn't distort them.</li>
<li>We combine the two teams' ratings into expected goals for each side, then use the Poisson
distribution to compute the probability of every scoreline from 0–0 to 8–8.</li>
<li>Adding up the scorelines gives the probability of each outcome we tip on: home win, draw, away win,
and over or under 2.5 goals.</li>
<li>We publish the most confident market as our tip. After full time it is graded automatically and
added to our <a href="/results/">public results</a>.</li></ol>
<h2>Using the fair odds</h2>
<p>Fair odds are 1 ÷ probability. If our model gives a tip 60%, the fair odds are 1.67. A bet is only worth
taking if the bookmaker offers more than that.</p>
<h2>Limits</h2>
<p>The model doesn't know about injuries, suspensions, rotation or motivation. Read the tip as a starting
point, not a promise.</p>"""
        return self.layout("/about/", f"How Our Football Predictions Work | {self.cfg['site_name']}",
                           "The statistical model behind our football betting tips, explained.", body)

    def responsible(self):
        body = """<h1>Responsible Gambling</h1>
<p>Betting should be entertainment, not a way to make money or pay debts.</p>
<ul><li>You must be 18 or older to bet in Kenya.</li>
<li>Set a budget before you bet, and never chase losses.</li>
<li>Never bet with money meant for rent, school fees, food or loan repayments.</li>
<li>Use the deposit limits and self-exclusion tools your bookmaker offers.</li>
<li>Only use bookmakers licensed by the <a href="https://bclb.go.ke" rel="noopener" target="_blank">Betting
Control and Licensing Board (BCLB)</a>.</li></ul>
<h2>Warning signs</h2>
<p>Betting more than you planned, borrowing to bet, hiding betting from family, or feeling anxious when you
can't bet are all signs to stop and get help.</p>
<h2>Get help</h2>
<p>Talk to someone you trust, or contact the BCLB and your bookmaker's support team to self-exclude.
Free, confidential counselling is available through Kenya's mental health helplines, for example the Kenya Red
Cross helpline <b>1199</b>.</p>
<h2>Fixed-match scams</h2>
<p>Sites selling "fixed matches", "100% sure" tickets or "inside club information" are scams. Nobody can
guarantee a football result. Don't pay them.</p>"""
        return self.layout("/responsible-gambling/", f"Responsible Gambling | {self.cfg['site_name']}",
                           "Responsible gambling advice and help for bettors in Kenya.", body)

    def vip_soon(self):
        body = """<h1>VIP Tips: coming soon</h1>
<p class="lead">We're building up a public track record first. Meanwhile every tip is free on the home page.</p>
<p><a class="btn" href="/">See today's free tips</a> <a class="btn alt" href="/results/">Check our results</a></p>"""
        html = self.layout("/vip/", f"VIP Tips Coming Soon | {self.cfg['site_name']}", "VIP tips coming soon.", body)
        self.urls.remove("/vip/")
        return html.replace("<head>", '<head><meta name="robots" content="noindex">', 1)

    def not_found(self):
        body = """<h1>Page not found</h1>
<p class="lead">That page doesn't exist, or the match has been removed.</p>
<p><a class="btn" href="/">See today's tips</a></p>"""
        return self.layout("/404", f"Page not found | {self.cfg['site_name']}", "Page not found.", body)

    def write_all(self, dist, preds):
        (dist / "style.css").write_text(CSS.strip())
        self.write(dist, "/", self.home(preds))
        self.write(dist, "/results/", self.results(preds))
        # Always write /vip/ (the host keeps old files), but never with placeholder payment details.
        self.write(dist, "/vip/", self.vip(preds) if self.vip_ready else self.vip_soon())
        self.write(dist, "/about/", self.about())
        self.write(dist, "/responsible-gambling/", self.responsible())
        for p in preds:
            self.write(dist, f"/predictions/{p['slug']}/", self.match(p))
        (dist / "404.html").write_text(self.not_found())
        self.urls.remove("/404")
        today = datetime.now(self.tz).date().isoformat()
        urls = "".join(f"<url><loc>{self.base}{u}</loc><lastmod>{today}</lastmod></url>" for u in self.urls)
        (dist / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>'
                                          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
                                          f"{urls}</urlset>")
        robots = "User-agent: *\nAllow: /\n"
        if self.demo:
            robots = "User-agent: *\nDisallow: /\n"  # keep demo builds out of Google
        (dist / "robots.txt").write_text(robots + f"Sitemap: {self.base}/sitemap.xml\n")
        return len(self.urls)
