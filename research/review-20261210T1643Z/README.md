# Final intelligence review

Question: review the two accepted IMD PICKS specialist handoffs for 11 NHL and three NBA fixtures on December 11, 2026 UTC, select a conditional primary and distinct runner-up, and decide whether evidence and price justify betting.

Deliverables are [the Markdown report](../../artifacts/report.md) and [the native JSON bundle](../../artifacts/report.json). Both retain 14 NO BET verdicts. The final review records changed rankings, new Boston injury evidence, schedule conflicts, differing source snapshots, and absent executable local prices. Earlier accepted files are preserved.

`observations.json` preserves the complete public main-board pairs observed at 16:45:13 UTC, with separate source generation times and bounded one-request access results. `evidence.json` contains short dated extracts, factual notes, sources, scenario additions and the timestamp convention. Direct NHL 403 responses were respected; the official material was read through indexed extracts. An intermediate web view and the captured direct board differed, so no chronological movement is asserted from that discrepancy. No login, geolocation override, paid access or sportsbook account was used.

The earlier normal-margin screen is an uncalibrated research model. Its inputs and structural assumptions are retained centrally; the final reviewer ranks all four observed moneyline/handicap sides by their minimum enumerated full-win probability, includes observed SRS variants and additional declared injury stresses. Scenario minima are not guaranteed bounds. No fitted injury effect or total/player-prop distribution was invented. Local prices, jurisdiction and final lineups remain gaps. Three stages are recorded, including the two inherited contributors; no independent parallel swarm ran.

Offline reproduction and validation need only Python 3's standard library:

```sh
python3 research/review-20261210T1643Z/review.py
python3 research/review-20261210T1643Z/validate.py
```

`review.py` writes the Markdown first, then corresponding JSON, and uses a fresh generation timestamp when rerun. `validate.py` parses both files, independently checks arithmetic, probability/settlement sums, timestamps and ordered primary/alternative parity, and writes `validation.json` with artifact hashes. These checks establish local integrity only, not the truth or calibration of the research. `collect.py` is the optional live public-source collector; it is not needed for offline verification and should not be rerun to reproduce the frozen quotes.
