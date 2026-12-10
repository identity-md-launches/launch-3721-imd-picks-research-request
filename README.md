# IMD PICKS: statistics handoff

## Stage 2 markets specialist

[specialist-markets.md](specialist-markets.md) adds a dated DraftKings Network board for all 14 fixtures, both sides of full-game moneylines, handicaps and totals, selected primary and runner-up forecasts, illustrative implied probabilities and EV, settlement sources, limited observed movement, and access gaps. Its [board, offline calculation, outcomes and movement record](research/markets-20261210T1632Z/) preserve the transient observations. All events remain **NO BET**: the model is uncalibrated, local executable prices/availability were not verified, and lineup uncertainties remain. One assistant did this stage; no other agent or independent reviewer ran.

The requested `artifacts/` path is excluded from submission by the final task rule, so the report is at the repository root.

## Stage 1 statistics specialist

[specialist-stats.md](specialist-stats.md) covers the 14 supplied NHL/NBA fixtures as Stage 1 of 3: dated team evidence, conditional primary/alternative forecasts, uncertainty, injuries and rest.

The final task rule excludes `artifacts/` from submission, so the requested specialist report is delivered at the repository root. Supporting files use the unique run directory `research/stats-20261210T162210Z/`.

Recompute with Python 3, using only its standard library and the supplied local inputs:

```sh
python3 research/stats-20261210T162210Z/model.py
```

This regenerates `probabilities.json` without network access. The normal-margin screen is explicitly uncalibrated; all events are **NO BET** because prices, event-specific availability and book settlement rules were not verified. Missing evidence is recorded, not supplied with invented values. Research was conducted by one assistant; no other swarm agent or independent reviewer ran.

The [access log](research/stats-20261210T162210Z/access-log.md) records source limitations. [Local verification passed](research/stats-20261210T162210Z/validation.json) for 14 events and 28 outcomes, including deterministic recomputation, probability bounds, identifier ordering and report consistency. It does not establish predictive accuracy or certify source truth.
