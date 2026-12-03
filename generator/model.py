"""Poisson goal model: turns home/away league tables into match probabilities and a tip."""
import math

MAX_GOALS = 8
SHRINK_GAMES = 3  # pull small samples toward the league average
HOME_ADV = 1.15   # home sides score ~15% above average in Europe's top leagues


def _poisson(k, lam):
    return math.exp(-lam) * lam ** k / math.factorial(k)


def team_strengths(home_table, away_table):
    """home_table/away_table: {team: (played, goals_for, goals_against)} for home and away games.

    Returns (strengths, league_avgs) where strengths[team] has home/away attack/defence factors.
    """
    hp = sum(v[0] for v in home_table.values()) or 1
    avg_home_goals = sum(v[1] for v in home_table.values()) / hp or 1.4
    ap = sum(v[0] for v in away_table.values()) or 1
    avg_away_goals = sum(v[1] for v in away_table.values()) / ap or 1.1
    overall_only = home_table is away_table
    if overall_only:  # rate teams on the overall table, then add home advantage below
        avg_away_goals = avg_home_goals

    def factor(goals, played, avg):
        return ((goals + avg * SHRINK_GAMES) / (played + SHRINK_GAMES)) / avg

    strengths = {}
    for team in set(home_table) | set(away_table):
        p, gf, ga = home_table.get(team, (0, 0, 0))
        q, agf, aga = away_table.get(team, (0, 0, 0))
        strengths[team] = {
            "home_att": factor(gf, p, avg_home_goals),
            "home_def": factor(ga, p, avg_away_goals),
            "away_att": factor(agf, q, avg_away_goals),
            "away_def": factor(aga, q, avg_home_goals),
        }
    if overall_only:
        avg = avg_home_goals
        return strengths, (avg * HOME_ADV, avg * (2 - HOME_ADV))
    return strengths, (avg_home_goals, avg_away_goals)


def predict(home, away, strengths, avgs):
    avg_h, avg_a = avgs
    neutral = {"home_att": 1, "home_def": 1, "away_att": 1, "away_def": 1}
    h = strengths.get(home, neutral)
    a = strengths.get(away, neutral)
    lam_h = avg_h * h["home_att"] * a["away_def"]
    lam_a = avg_a * a["away_att"] * h["home_def"]

    ph = [_poisson(i, lam_h) for i in range(MAX_GOALS + 1)]
    pa = [_poisson(j, lam_a) for j in range(MAX_GOALS + 1)]
    home_w = draw = away_w = over25 = btts = 0.0
    best = (0, 0, 0.0)
    for i, x in enumerate(ph):
        for j, y in enumerate(pa):
            p = x * y
            if i > j:
                home_w += p
            elif i == j:
                draw += p
            else:
                away_w += p
            if i + j > 2:
                over25 += p
            if i > 0 and j > 0:
                btts += p
            if p > best[2]:
                best = (i, j, p)
    total = home_w + draw + away_w
    probs = {
        "1": home_w / total, "X": draw / total, "2": away_w / total,
        "1X": (home_w + draw) / total, "X2": (draw + away_w) / total,
        "O25": over25 / total, "U25": 1 - over25 / total,
        "BTTS_Y": btts / total, "BTTS_N": 1 - btts / total,
    }
    return {
        "xg": [round(lam_h, 2), round(lam_a, 2)],
        "probs": {k: round(v, 4) for k, v in probs.items()},
        "likely_score": [best[0], best[1]],
        "tip": choose_tip(probs),
    }


TIP_LABELS = {
    "1": "Home win", "X": "Draw", "2": "Away win",
    "1X": "Home win or draw", "X2": "Away win or draw",
    "O25": "Over 2.5 goals", "U25": "Under 2.5 goals",
    "BTTS_Y": "Both teams to score", "BTTS_N": "Both teams NOT to score",
}


TIP_MARKETS = ("1", "X", "2", "O25", "U25")  # the only outcomes we tip on


def choose_tip(probs):
    """Pick one of Home / Draw / Away / Over 2.5 / Under 2.5."""
    side = "1" if probs["1"] >= probs["2"] else "2"
    goals = "O25" if probs["O25"] >= probs["U25"] else "U25"
    if probs[side] >= 0.50:
        market = side
    elif probs[goals] >= 0.55:
        market = goals
    elif probs["X"] >= 0.30:
        market = "X"
    else:
        market = side if probs[side] >= probs[goals] else goals
    return {"code": market, "label": TIP_LABELS[market], "prob": round(probs[market], 4)}


def grade(tip_code, hg, ag):
    """Return True if the tip won for a final score of hg-ag."""
    return {
        "1": hg > ag, "X": hg == ag, "2": hg < ag,
        "1X": hg >= ag, "X2": hg <= ag,
        "O25": hg + ag > 2, "U25": hg + ag < 3,
        "BTTS_Y": hg > 0 and ag > 0, "BTTS_N": hg == 0 or ag == 0,
    }[tip_code]
