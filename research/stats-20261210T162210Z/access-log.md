# Source access and checkpoints

Run: `stats-20261210T162210Z`; research observation window **2026-12-10 16:22:10–16:28:00 UTC**. UTC here records when material was observed, not when the underlying games or publication occurred. No later game results were used. Searches were bounded batches, with no scheduled waiting or ongoing polling.

| Requested source | Observed response | Official fallback / disposition |
|---|---|---|
| [ESPN Edmonton–Buffalo](https://www.espn.com/nhl/game/_/gameId/401892894/oilers-sabres) | JavaScript/robot challenge | Oilers and Sabres club previews/practice notes; challenge not bypassed |
| [ESPN Knicks–Hornets](https://www.espn.com/nba/game/_/gameId/401937107/knicks-hornets) | Tool inaccessible | Official NBA fixture and injury report |
| [ESPN NHL summary API](https://site.api.espn.com/apis/site/v2/sports/hockey/nhl/summary?event=401892894) | HTTP 403 | Same official club fallback; event ID remains unverified |
| [ESPN NBA summary API](https://site.api.espn.com/apis/site/v2/sports/basketball/nba/summary?event=401937107) | HTTP 403 | Same official NBA fallback; event ID remains unverified |
| [NHL standings API](https://api-web.nhle.com/v1/standings/2026-12-10) | HTTP 403 / web inaccessible | Official club reports; secondary standings and analytic SRS clearly attributed |
| [NHL schedule API](https://api-web.nhle.com/v1/schedule/2026-12-10) | HTTP 403 | Official club fixture material; supplied UTC retained with conflicts flagged |
| [NBA schedule JSON](https://cdn.nba.com/static/json/staticData/scheduleLeagueV2.json) | HTTP 403 | Official NBA/club fixtures; secondary dated results used for rest |
| [Hockey-Reference season table](https://www.hockey-reference.com/leagues/NHL_2027.html) | Direct open inaccessible; search returned the table text | Numeric SRS/sample inputs transcribed from that observed indexed extract; participating-team records reconciled to dated standings; unrelated stale rows excluded |
| [Basketball-Reference season table](https://www.basketball-reference.com/leagues/NBA_2027.html) | Direct open inaccessible; indexed standings available | Not used for probability inputs; Read the Game supplies dated opponent-adjusted ratings |

Opened successfully: [Read the Game adjusted ratings](https://readthegame.com/today?ratings=adjusted), its [method](https://readthegame.com/team/NYK?ratings=adjusted&season=2026-27), its three linked fixture/result pages, [secondary NHL standings](https://standingstoday.com/nhl/), the [NBA injury PDF](https://ak-static.cms.nba.com/referee/injury/Injury-Report_2026-12-10_10_45AM.pdf), the [Pacers preview](https://www.nba.com/pacers/news/preview-pacers-wizards-261209), and the NBA games hub. NBA report publication: **2026-12-10 15:45 UTC**. The older Dec 9 / early Dec 10 injury extracts were superseded by that report; the early extract misassigning Clarkson was excluded.

The official NHL articles linked in the report were available in **search-index extracts**, often with substantial article text. Direct opens of the Oilers preview, Sabres preview, Blues preview and Islanders/Jets previews returned inaccessible responses. Two exploratory Canadiens/Blue Jackets preview URL guesses also failed and were not cited as evidence. The actual Canadiens practice article and NHL coaching update were located by search. Indexed club content is useful attributable evidence but is not a live lineup feed; source freshness and final starters remain gaps. No repeated request attempted to defeat an access restriction.

Other opened analytical pages (Pascal Institute ratings/methodology and Puck Nightly team/rankings/standings) were background cross-checks and are **not inputs** to the submitted model. They were not additional agents. Old November and March lineups returned by broad searches were excluded. Secondary betting articles and search snippets were not promoted to executable odds observations; no sportsbook was logged into or quoted as verified.

Conflicts retained: Washington preview versus Kraken promotional start time; Washington last-game Monday/Tuesday labels; stale NBA Games Hub records versus dated completed-game pages; secondary Powell injury claims versus his absence from the current official report; unreconciled NBA venue records. Missing NHL injury audits, goalies and conditions remain unknown after the official fallbacks.

Checkpoint 1: source gaps identified and recorded in `checkpoint.json`. Checkpoint 2: all 14 conditional forecasts and alternatives computed by the local model. Checkpoint 3: report/JSON consistency and numerical invariants checked locally; these checks confer no independent research authority.
