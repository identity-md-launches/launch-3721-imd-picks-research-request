# IMD PICKS — Stage 2 markets specialist

Research window: **2026-12-10 16:31–16:39 UTC**. The 14 fixtures and ESPN IDs are the supplied brief, with team evidence and provisional probabilities reused from [Stage 1](specialist-stats.md). The source was the first party [DraftKings Network NHL betting splits](https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg=42133&itm_content=NHL&tb_edate=n7days&tb_page=1), its [NHL page 2](https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg=42133&itm_content=NHL&tb_edate=n7days&tb_page=2), and the [NBA betting splits](https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg=42648&tb_edate=n7days&tb_page=1). The pages attributed the lines to DraftKings Sportsbook. Their displayed updates were **11:32 a.m. ET (16:32 UTC)** for 13 games and **11:35 a.m. ET (16:35 UTC)** for Washington–Seattle on NHL page 2. These are transient quotes, not locked prices. [Machine-readable transcription and calculations](research/markets-20261210T1632Z/board.json) preserve the board because the source refreshes.

**All 14 event verdicts and tiers: NO BET.** A positive number in the EV screen is an inference from an uncalibrated normal-margin model, not an observed edge or a profit promise. DK Network says prices may differ by location; the actual wager slip, jurisdiction-specific price, and local availability were not observed. Final starters, lineup effects and model calibration remain insufficient for an actionable tier. Confidence **LOW**, risk **HIGH**, and value **unconfirmed** apply to every event, independently of the numerical p. No event is forced into HIGH PROBABILITY or BEST VALUE.

## Method, source scope, and settlement

All quotes below are **full game**. ML means two-way moneyline, PL the standard NHL ±1.5 puck line, and spread the NBA handicap. A/H means away/home in the event title; O/U means over/under at the stated total. Each row gives both sides of each main market from **one DraftKings Network batch**. This verifies a displayed market, not an executable price. The book displayed puck-drop times 10 minutes later than the brief for the 00:00 and 02:00 UTC NHL games and 02:40 UTC for Washington–Seattle versus the brief's 02:30; the three NBA listings likewise showed 19:10 ET versus supplied 00:00 UTC. These conflicts are unresolved, particularly Washington–Seattle.

The [2026 DraftKings Kansas house rules, hockey pp. 114–115](https://boothillcasino.com/wp-content/uploads/2026/10/KS-DKE-House-Rules-v13.0-EN-CLEAN-9.2.26.pdf#page=115) state that hockey markets include overtime unless marked regulation, and add one goal to the shootout winner for settlement. The [basketball rules, p. 47](https://boothillcasino.com/wp-content/uploads/2026/10/KS-DKE-House-Rules-v13.0-EN-CLEAN-9.2.26.pdf#page=47) include overtime in full-game NBA markets, subject to their stated exceptions. The [DraftKings spread explanation](https://support.draftkings.com/dk/en-us/what-is-a-point-spread-bet?id=kb_article_view&sysparm_article=KB0010595) defines a push when adjusted scores tie. Every selected handicap here ends in .5, so a normal completed game cannot push; no whole, quarter, DNB, or Asian line is evaluated. Kansas rules support the modeled settlement convention but do not establish which jurisdiction's rules or lines a reader would receive.

For each quoted selection, decimal odds `o` convert from American odds, implied probability is `1/o`, and **illustrative** EV is `p × o − 1`. The p is the Stage 1 normal-margin screening output, recomputed at the *quoted* line where Stage 1's reference line was absent. It is not a calibrated win probability, particularly for discrete NHL one-goal scores and overtime. Totals are recorded as market context, with no total-goals/points probability model and no total EV. The two forecast outcomes can overlap and are not a two-bet portfolio.

Stage 1 reference outcomes **EDM +1.5, MTL +1.5, WSH +1.5, NYK −3.5 and IND +3.5** were absent from the observed main board; each reference price is **not observed**, and no EV is assigned to those original lines. The report substitutes a quoted standard side or quoted NBA spread and recomputes p at that line. Quoted outcomes retain **executable price = not observed** because a local bet slip was unavailable.

For any future DNB, Asian, whole or quarter line, estimate win, half-win, half-loss and loss separately and use `EV = win×(o−1) + halfWin×(o−1)/2 − halfLoss/2 − loss`; without those components, report **no EV and no bet**. After executable odds, local rules, availability and sufficient evidence are verified, HIGH PROBABILITY needs p≥65% and EV≥+1%, and BEST VALUE needs p≥40% and EV≥+3%. None clears the evidence and availability gates here, regardless of illustrative arithmetic.

### NHL board — displayed 16:32 UTC, except #11 at 16:35 UTC

| # | Away @ home | ML A / H | PL A / H, line then price | Total, O / U prices |
|---:|---|---|---|---|
| 1 | EDM @ BUF | −125 / +105 | EDM −1.5 +200 / BUF +1.5 −245 | 6.5: −102 / −118 |
| 2 | ANA @ MTL | +136 / −162 | ANA +1.5 −180 / MTL −1.5 +150 | 6.5: −135 / +114 |
| 3 | VGK @ OTT | +110 / −130 | VGK +1.5 −238 / OTT −1.5 +195 | 5.5: −125 / +105 |
| 4 | BOS @ TBL | +130 / −155 | BOS +1.5 −205 / TBL −1.5 +170 | 5.5: −120 / +100 |
| 5 | PIT @ FLA | +164 / −198 | PIT +1.5 −142 / FLA −1.5 +120 | 6.5: −110 / −110 |
| 6 | CGY @ NYI | +145 / −175 | CGY +1.5 −180 / NYI −1.5 +150 | 6.5: +114 / −135 |
| 7 | MIN @ CBJ | −148 / +124 | MIN −1.5 +170 / CBJ +1.5 −205 | 5.5: −125 / +105 |
| 8 | CHI @ WPG | +185 / −225 | CHI +1.5 −135 / WPG −1.5 +114 | 6.5: +114 / −135 |
| 9 | STL @ UTA | +120 / −142 | STL +1.5 −225 / UTA −1.5 +185 | 6.5: −102 / −118 |
| 10 | NSH @ VAN | −285 / +230 | NSH −1.5 −110 / VAN +1.5 −110 | 6.5: −108 / −112 |
| 11 | WSH @ SEA | −180 / +150 | WSH −1.5 +130 / SEA +1.5 −155 | 6.5: −122 / +102 |

### NBA board — displayed 16:32 UTC

| # | Away @ home | ML A / H | Spread A / H, line then price | Total, O / U prices |
|---:|---|---|---|---|
| 12 | NYK @ CHA | −197 / +165 | NYK −4.5 −115 / CHA +4.5 −105 | 208.5: −108 / −112 |
| 13 | CHI @ ORL | +261 / −324 | CHI +8.5 −119 / ORL −8.5 −102 | 222.5: −110 / −110 |
| 14 | IND @ WAS | −197 / +164 | IND −4.5 −115 / WAS +4.5 −105 | 233.5: −107 / −113 |

**Observed movement, limited to NHL two-way away ML:** an earlier [DK Network NHL split page](https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_edate=n7days&tb_eg=42133&tb_emt=0) displayed an update of **06:11 ET (11:11 UTC)**; the 11:32 ET page showed #1 EDM −118→−125, #2 ANA +136→+136, #3 VGK +105→+110, #4 BOS +130→+130, #5 PIT +150→+164, #6 CGY +145→+145, #7 MIN −162→−148, #8 CHI +190→+185, #9 STL +110→+120, #10 NSH −225→−285. This is displayed price change between snapshots, not a measured opening-to-current move or a reason to bet. Earlier synchronized quotes for #11 and the NBA games were **not observed**; no movement is inferred for them. The updated page can no longer reproduce the earlier view, which is transcribed in [movement.json](research/markets-20261210T1632Z/movement.json).

## 1. Edmonton Oilers at Buffalo Sabres

Supplied start 2026-12-11T00:00Z · supplied ESPN 401892894 · **NO BET**. Primary **EDM ML −125**: p 57.3%, implied 55.6%, screen EV +3.1%; runner-up **BUF +1.5 PL −245**: p 65.3%, implied 71.0%, screen EV −8.0%.

**Evidence:** Edmonton's stronger SRS and road record support the away moneyline lean in [Stage 1](specialist-stats.md#1-edmonton-oilers-vs-buffalo-sabres). **Limitation:** Buffalo's lineup and both starters need confirmation, and the protected Buffalo price is unattractive in the screen.

## 2. Anaheim Ducks at Montreal Canadiens

Supplied start 2026-12-11T00:00Z · supplied ESPN 401892895 · **NO BET**. Primary **ANA +1.5 PL −180**: p 67.8%, implied 64.3%, screen EV +5.5%; runner-up **MTL ML −162**: p 54.6%, implied 61.8%, screen EV −11.7%. Stage 1's MTL +1.5 reference line was not displayed on the main board.

**Evidence:** The teams' narrow adjusted-margin gap supports an Anaheim one-goal cushion despite Montreal's slight home edge in [Stage 1](specialist-stats.md#2-anaheim-ducks-vs-montreal-canadiens). **Limitation:** Both teams' poor recent form and unresolved skater availability make the numerical cushion uncertain.

## 3. Vegas Golden Knights at Ottawa Senators

Supplied start 2026-12-11T00:00Z · supplied ESPN 401892896 · **NO BET**. Primary **VGK +1.5 PL −238**: p 68.3%, implied 70.4%, screen EV −3.0%; runner-up **OTT ML −130**: p 54.0%, implied 56.5%, screen EV −4.5%.

**Evidence:** Comparable adjusted margins and strong venue records support a close-game forecast in [Stage 1](specialist-stats.md#3-vegas-golden-knights-vs-ottawa-senators). **Limitation:** Both displayed prices exceed screen fair value, with goalies still unconfirmed.

## 4. Boston Bruins at Tampa Bay Lightning

Supplied start 2026-12-11T00:00Z · supplied ESPN 401892897 · **NO BET**. Primary **BOS +1.5 PL −205**: p 70.7%, implied 67.2%, screen EV +5.2%; runner-up **TBL ML −155**: p 51.3%, implied 60.8%, screen EV −15.7%.

**Evidence:** Boston's slightly better adjusted season margin supports a protected away outcome in [Stage 1](specialist-stats.md#4-boston-bruins-vs-tampa-bay-lightning). **Limitation:** Tampa Bay forward statuses and starters may shift scoring strength more than the model's stress allowance.

## 5. Pittsburgh Penguins at Florida Panthers

Supplied start 2026-12-11T00:00Z · supplied ESPN 401892898 · **NO BET**. Primary **PIT +1.5 PL −142**: p 61.8%, implied 58.7%, screen EV +5.2%; runner-up **FLA ML −198**: p 60.9%, implied 66.4%, screen EV −8.3%.

**Evidence:** Pittsburgh's reported recent improvement supports the protected side while Florida's season margin supports the outright alternative in [Stage 1](specialist-stats.md#5-pittsburgh-penguins-vs-florida-panthers). **Limitation:** The brief upswing has no calibrated weight and the goalie pairing is unknown.

## 6. Calgary Flames at New York Islanders

Supplied start 2026-12-11T00:00Z · supplied ESPN 401892899 · **NO BET**. Primary **NYI ML −175**: p 63.7%, implied 63.6%, screen EV +0.1%; runner-up **NYI −1.5 PL +150**: p 41.1%, implied 40.0%, screen EV +2.7%.

**Evidence:** The season SRS gap supports New York despite its modest home split in [Stage 1](specialist-stats.md#6-calgary-flames-vs-new-york-islanders). **Limitation:** Neither small screen margin survives plausible goalie or lineup shifts.

## 7. Minnesota Wild at Columbus Blue Jackets

Supplied start 2026-12-11T00:00Z · supplied ESPN 401892900 · **NO BET**. Primary **MIN ML −148**: p 57.4%, implied 59.7%, screen EV −3.8%; runner-up **CBJ +1.5 PL −205**: p 65.2%, implied 67.2%, screen EV −3.0%.

**Evidence:** Minnesota's stronger adjusted season margin and road results support the away lean in [Stage 1](specialist-stats.md#7-minnesota-wild-vs-columbus-blue-jackets). **Limitation:** Both prices fail the screen and goalie and player-injury checks are incomplete.

## 8. Chicago Blackhawks at Winnipeg Jets

Supplied start 2026-12-11T00:00Z · supplied ESPN 401892901 · **NO BET**. Primary **CHI +1.5 PL −135**: p 59.1%, implied 57.4%, screen EV +2.9%; runner-up **WPG ML −225**: p 63.6%, implied 69.2%, screen EV −8.2%.

**Evidence:** Winnipeg's stronger adjusted margin supports a home winner while Chicago's season meetings support considering protection for the visitor in [Stage 1](specialist-stats.md#8-chicago-blackhawks-vs-winnipeg-jets). **Limitation:** That head-to-head sample is tiny and neither goalie was verified.

## 9. St. Louis Blues at Utah Mammoth

Supplied start 2026-12-11T02:00Z · supplied ESPN 401892902 · **NO BET**. Primary **STL +1.5 PL −225**: p 75.1%, implied 69.2%, screen EV +8.4%; runner-up **STL ML +120**: p 54.0%, implied 45.5%, screen EV +18.7%.

**Evidence:** St. Louis's adjusted margin and recent form support the away outcomes in [Stage 1](specialist-stats.md#9-st-louis-blues-vs-utah-mammoth). **Limitation:** Utah's strong home split, unresolved absences and starters make the large apparent EV especially model-sensitive.

## 10. Nashville Predators at Vancouver Canucks

Supplied start 2026-12-11T02:00Z · supplied ESPN 401892903 · **NO BET**. Primary **NSH ML −285**: p 65.3%, implied 74.0%, screen EV −11.8%; runner-up **NSH −1.5 PL −110**: p 42.7%, implied 52.4%, screen EV −18.5%.

**Evidence:** Vancouver's weak season and home results support Nashville directionally in [Stage 1](specialist-stats.md#10-nashville-predators-vs-vancouver-canucks). **Limitation:** The prices demand much stronger Nashville outcomes than this uncalibrated screen supports, and starters are unknown.

## 11. Washington Capitals at Seattle Kraken

Supplied start 2026-12-11T02:30Z · supplied ESPN 401892904 · **NO BET**. Primary **SEA +1.5 PL −155**: p 68.9%, implied 60.8%, screen EV +13.4%; runner-up **WSH ML −180**: p 53.3%, implied 64.3%, screen EV −17.0%. The book listing was 21:40 ET (02:40 UTC), a ten-minute conflict.

**Evidence:** Seattle's better home results and Washington's small adjusted-margin lead support a close game in [Stage 1](specialist-stats.md#11-washington-capitals-vs-seattle-kraken). **Limitation:** The fixture time conflict, absent goalie confirmation and discrete-goal modeling make this screen particularly uncertain.

## 12. New York Knicks at Charlotte Hornets

Supplied start 2026-12-11T00:00Z · supplied ESPN 401937107 · **NO BET**. Primary **NYK ML −197**: p 61.2%, implied 66.3%, screen EV −7.7%; runner-up **NYK −4.5 spread −115**: p 46.4%, implied 53.5%, screen EV −13.2%. Stage 1's −3.5 reference was replaced by the observed −4.5.

**Evidence:** New York's better schedule-adjusted margin supports an outright lean in [Stage 1](specialist-stats.md#12-new-york-knicks-vs-charlotte-hornets). **Limitation:** Both prices fail the screen; the lineup and numerical venue splits remain unresolved.

## 13. Chicago Bulls at Orlando Magic

Supplied start 2026-12-11T00:00Z · supplied ESPN 401937108 · **NO BET**. Primary **CHI +8.5 spread −119**: p 63.1%, implied 54.3%, screen EV +16.2%; runner-up **ORL ML −324**: p 64.5%, implied 76.4%, screen EV −15.5%.

**Evidence:** Orlando's adjusted defensive advantage supports its outright outcome while the large spread offers Chicago protection in [Stage 1](specialist-stats.md#13-chicago-bulls-vs-orlando-magic). **Limitation:** The venue split is unreconciled and player availability may overwhelm the screen's assumed margin.

## 14. Indiana Pacers at Washington Wizards

Supplied start 2026-12-11T00:00Z · supplied ESPN 401937109 · **NO BET**. Primary **WAS +4.5 spread −105**: p 62.3%, implied 51.2%, screen EV +21.7%; runner-up **IND ML −197**: p 52.4%, implied 66.3%, screen EV −21.0%. Stage 1's IND +3.5 reference was unavailable on the main board.

**Evidence:** Indiana's modest adjusted-margin advantage supports a close-game forecast and the Wizards with quoted points in [Stage 1](specialist-stats.md#14-indiana-pacers-vs-washington-wizards). **Limitation:** Haliburton's reintegration, incomplete venue evidence and a large model–market disagreement leave this as an unvalidated inference.

## Agent

Role: **Stage 2 markets specialist**. **One assistant (GPT-6 / Codex) ran this work**; no separate swarm agent, independent reviewer or bettor ran. The brief's settled 2–0 value-pick record with 93 void/no-picks was used only as calibration context and not as evidence for these events. No bets were placed, no bookmaker account was used, and no market was guaranteed.

**Access and checkpoints.** The direct DraftKings sportsbook league/API view did not yield an event-specific executable board (403 or page shell). A FanDuel navigation fallback was inaccessible, and no access control was bypassed. DraftKings Network provided the one usable first party market board; its explicit national/jurisdiction caveat remains. Checkpoint 1: the displayed NHL/NBA board and update times were transcribed. Checkpoint 2: the displayed sides and totals were paired by event and quote period. Checkpoint 3: [offline calculation](research/markets-20261210T1632Z/calculate.py) generated [outcomes](research/markets-20261210T1632Z/outcomes.json) and verified decimal conversion, implied probabilities and half-point EV arithmetic. This checks transcription consistency and arithmetic only, not predictive accuracy or ability to place a wager. Stage 3 should verify each fixture, actual local slip, line/price, jurisdictional rules, starters and final lineups, then reassess calibration before any tier can change.
