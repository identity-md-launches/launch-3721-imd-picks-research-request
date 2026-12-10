"""Recompute the Stage 2 market screen from the recorded DraftKings Network board.

Quotes are transcribed observations, not a live feed or proof of local availability.
"""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STATS = ROOT.parents[1] / "research/stats-20261210T162210Z/probabilities.json"
SOURCE = "https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg="

# Event: away ML, home ML, away handicap, away handicap price,
#        home handicap, home handicap price. American odds.
LINES = {
    1: (-125, 105, -1.5, 200, 1.5, -245),
    2: (136, -162, 1.5, -180, -1.5, 150),
    3: (110, -130, 1.5, -238, -1.5, 195),
    4: (130, -155, 1.5, -205, -1.5, 170),
    5: (164, -198, 1.5, -142, -1.5, 120),
    6: (145, -175, 1.5, -180, -1.5, 150),
    7: (-148, 124, -1.5, 170, 1.5, -205),
    8: (185, -225, 1.5, -135, -1.5, 114),
    9: (120, -142, 1.5, -225, -1.5, 185),
    10: (-285, 230, -1.5, -110, 1.5, -110),
    11: (-180, 150, -1.5, 130, 1.5, -155),
    12: (-197, 165, -4.5, -115, 4.5, -105),
    13: (261, -324, 8.5, -119, -8.5, -102),
    14: (-197, 164, -4.5, -115, 4.5, -105),
}

# Full-game total; both sides from the same observation as the game lines.
TOTALS = {
    1: (6.5, -102, -118), 2: (6.5, -135, 114),
    3: (5.5, -125, 105), 4: (5.5, -120, 100),
    5: (6.5, -110, -110), 6: (6.5, 114, -135),
    7: (5.5, -125, 105), 8: (6.5, 114, -135),
    9: (6.5, -102, -118), 10: (6.5, -108, -112),
    11: (6.5, -122, 102), 12: (208.5, -108, -112),
    13: (222.5, -110, -110), 14: (233.5, -107, -113),
}

# (side, market) for the primary and distinct runner-up. A few differ from
# Stage 1 because its proposed handicap was not displayed on the main board.
PICKS = {
    1: (("away", "moneyline"), ("home", "handicap")),
    2: (("away", "handicap"), ("home", "moneyline")),
    3: (("away", "handicap"), ("home", "moneyline")),
    4: (("away", "handicap"), ("home", "moneyline")),
    5: (("away", "handicap"), ("home", "moneyline")),
    6: (("home", "moneyline"), ("home", "handicap")),
    7: (("away", "moneyline"), ("home", "handicap")),
    8: (("away", "handicap"), ("home", "moneyline")),
    9: (("away", "handicap"), ("away", "moneyline")),
    10: (("away", "moneyline"), ("away", "handicap")),
    11: (("home", "handicap"), ("away", "moneyline")),
    12: (("away", "moneyline"), ("away", "handicap")),
    13: (("away", "handicap"), ("home", "moneyline")),
    14: (("home", "handicap"), ("away", "moneyline")),
}

def decimal(a):
    return 1 + (a / 100 if a > 0 else 100 / -a)

def probability(mu, side, handicap, sigma):
    z = ((mu if side == "away" else -mu) + handicap) / sigma
    return (1 + math.erf(z / math.sqrt(2))) / 2

stats = json.loads(STATS.read_text())["events"]
assert len(stats) == len(LINES) == len(PICKS) == len(TOTALS) == 14
board, outcomes = [], []
for e in stats:
    n = e["event"]
    away_ml, home_ml, away_h, away_hp, home_h, home_hp = LINES[n]
    total, over, under = TOTALS[n]
    board.append({
        "event": n, "league": e["league"], "away": e["away"], "home": e["home"],
        "source": SOURCE + ("42133" if n <= 11 else "42648"),
        "source_page": 2 if n == 11 else 1,
        "display_updated_et": "2026-12-10 11:35 ET" if n == 11 else "2026-12-10 11:32 ET",
        "period": "full game", "moneyline": {"away": away_ml, "home": home_ml},
        "handicap_market": "puck line" if n <= 11 else "spread",
        "handicap": {"away": {"line": away_h, "american": away_hp},
                     "home": {"line": home_h, "american": home_hp}},
        "total": {"line": total, "over": over, "under": under},
        "local_availability_verified": False,
    })
    row = {"event": n, "league": e["league"], "away": e["away"], "home": e["home"],
           "confidence": "LOW", "risk": "HIGH", "verdict": "NO BET", "tier": "NO BET",
           "outcomes": []}
    for role, (side, market) in zip(("primary", "runner-up"), PICKS[n]):
        line = 0 if market == "moneyline" else away_h if side == "away" else home_h
        american = (away_ml if side == "away" else home_ml) if market == "moneyline" else (away_hp if side == "away" else home_hp)
        p = probability(e["away_margin_model"], side, line, 2.6 if n <= 11 else 12)
        odds = decimal(american)
        item = {"role": role, "team": e[side], "market": market, "line": line,
                "american": american, "decimal": round(odds, 6),
                "p_screen": round(p, 6), "implied": round(1 / odds, 6),
                "illustrative_EV": round(p * odds - 1, 6),
                "push_or_half_win_probability": 0,
                "local_availability_verified": False, "actionable": False}
        assert 0 < p < 1 and abs(item["illustrative_EV"] - (p * odds - 1)) < 1e-6
        row["outcomes"].append(item)
    assert row["outcomes"][0]["market"] != row["outcomes"][1]["market"] or row["outcomes"][0]["team"] != row["outcomes"][1]["team"]
    outcomes.append(row)

(ROOT / "board.json").write_text(json.dumps({"book_display": "DraftKings Network / DraftKings Sportsbook", "rows": board}, indent=2) + "\n")
(ROOT / "outcomes.json").write_text(json.dumps({"method": "Stage 1 uncalibrated normal-margin screen at displayed DraftKings Network odds; EV is illustrative, not actionable", "rows": outcomes}, indent=2) + "\n")
for r in outcomes:
    print(r["event"], r["away"] + "/" + r["home"], " | ".join(f'{o["role"]} {o["team"]} {o["market"]} {o["line"]:+g} {o["american"]:+d} p={o["p_screen"]:.3f} imp={o["implied"]:.3f} EV={o["illustrative_EV"]:+.3f}' for o in r["outcomes"]))
