"""Offline sensitivity screen, not a fitted or calibrated betting model."""
import itertools
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVENTS = [
    (1, "NHL", "EDM", "BUF", 401892894, "00:00", [("EDM", 0), ("EDM", 1.5)]),
    (2, "NHL", "ANA", "MTL", 401892895, "00:00", [("MTL", 1.5), ("MTL", 0)]),
    (3, "NHL", "VGK", "OTT", 401892896, "00:00", [("VGK", 1.5), ("OTT", 0)]),
    (4, "NHL", "BOS", "TBL", 401892897, "00:00", [("BOS", 1.5), ("TBL", 0)]),
    (5, "NHL", "PIT", "FLA", 401892898, "00:00", [("FLA", 0), ("PIT", 1.5)]),
    (6, "NHL", "CGY", "NYI", 401892899, "00:00", [("NYI", 0), ("NYI", -1.5)]),
    (7, "NHL", "MIN", "CBJ", 401892900, "00:00", [("MIN", 0), ("CBJ", 1.5)]),
    (8, "NHL", "CHI", "WPG", 401892901, "00:00", [("WPG", 0), ("CHI", 1.5)]),
    (9, "NHL", "STL", "UTA", 401892902, "02:00", [("STL", 1.5), ("STL", 0)]),
    (10, "NHL", "NSH", "VAN", 401892903, "02:00", [("NSH", 0), ("NSH", -1.5)]),
    (11, "NHL", "WSH", "SEA", 401892904, "02:30", [("WSH", 0), ("WSH", 1.5)]),
    (12, "NBA", "NYK", "CHA", 401937107, "00:00", [("NYK", 0), ("NYK", -3.5)]),
    (13, "NBA", "CHI", "ORL", 401937108, "00:00", [("ORL", 0), ("CHI", 8.5)]),
    (14, "NBA", "IND", "WAS", 401937109, "00:00", [("IND", 0), ("IND", 3.5)]),
]

def cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))

def margin(a, h, key, prior, home_edge):
    return a["n"] / (a["n"] + prior) * a[key] - h["n"] / (h["n"] + prior) * h[key] - home_edge

def probability(away_margin, selected_away, line, sigma):
    return cdf(((away_margin if selected_away else -away_margin) + line) / sigma)

def calculate(data):
    output = []
    for n, league, away, home, espn, start, selections in EVENTS:
        hockey = league == "NHL"
        inputs = data[league.lower()]
        key = "srs" if hockey else "net"
        a, h = inputs[away], inputs[home]
        edge, sigma = (0.2, 2.6) if hockey else (2.0, 12.0)
        shifts = [-0.35, 0, 0.35] if hockey else {12: [-2, 0], 13: [-1.5, 0, 1.5], 14: [0, 3]}[n]
        mu = margin(a, h, key, 20, edge)
        row = {"event": n, "league": league, "away": away, "home": home,
               "espn_id_supplied_unverified": espn, "starts_utc_supplied": f"2026-12-11T{start}:00Z",
               "away_margin_model": mu, "confidence": "LOW", "risk": "HIGH",
               "verdict": "NO BET", "tier": "NO BET", "outcomes": []}
        for role, (team, line) in zip(["primary", "runner-up"], selections):
            choose_away = team == away
            p = probability(mu, choose_away, line, sigma)
            cases = []
            for prior, home_edge, sd, shift in itertools.product(
                    [10, 20, 30], [0.1, 0.2, 0.3] if hockey else [1, 2, 3],
                    [2.3, 2.6, 3.0] if hockey else [11, 12, 15], shifts):
                cases.append(probability(margin(a, h, key, prior, home_edge) + shift,
                                         choose_away, line, sd))
            out = {"role": role, "team": team, "handicap": line,
                   "market": "moneyline" if line == 0 else "puck line" if hockey else "spread",
                   "p_full_win": p, "sensitivity_range": [min(cases), max(cases)],
                   "key_scenarios": [{"away_margin_shift": shift,
                                      "p_full_win": probability(mu + shift, choose_away, line, sigma)}
                                     for shift in shifts],
                   "price": "not observed", "implied_probability": None, "EV": None,
                   "availability_verified": False, "book_settlement_verified": False,
                   "reference_convention": "Full game including overtime; NHL includes shootout winner. Half-point handicap cannot push under this assumed convention."}
            assert 0 < out["sensitivity_range"][0] <= p <= out["sensitivity_range"][1] < 1
            row["outcomes"].append(out)
        output.append(row)
    return output

if __name__ == "__main__":
    data = json.loads((ROOT / "inputs.json").read_text())
    result = calculate(data)
    target = ROOT / "probabilities.json"
    target.write_text(json.dumps({"method": "Uncalibrated normal-margin sensitivity screen; assumptions in specialist-stats.md", "events": result}, indent=2) + "\n")
    for e in result:
        print(e["event"], "; ".join(f'{o["role"]}: {o["team"]} {o["handicap"]:+g} p={o["p_full_win"]:.3f} range={o["sensitivity_range"][0]:.3f}-{o["sensitivity_range"][1]:.3f} scenarios=' + ",".join(f'{s["away_margin_shift"]:+g}:{s["p_full_win"]:.3f}' for s in o["key_scenarios"]) for o in e["outcomes"]))
