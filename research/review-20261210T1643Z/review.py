"""Offline final-review calculations and matching native report renderer (stdlib only)."""
import datetime
import importlib.util
import itertools
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

ROOT = Path(__file__).resolve().parents[2]
RUN = Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('prior_screen',ROOT/'research/stats-20261210T162210Z/model.py')
screen=importlib.util.module_from_spec(spec);spec.loader.exec_module(screen)
inputs=json.loads((ROOT/'research/stats-20261210T162210Z/inputs.json').read_text())
observations=json.loads((RUN/'observations.json').read_text())
evidence=json.loads((RUN/'evidence.json').read_text())
earlier=json.loads((ROOT/'research/markets-20261210T1632Z/board.json').read_text())['rows']
prior_outcomes=json.loads((ROOT/'research/markets-20261210T1632Z/outcomes.json').read_text())['rows']
names=dict(EDM='Edmonton Oilers',BUF='Buffalo Sabres',ANA='Anaheim Ducks',MTL='Montreal Canadiens',VGK='Vegas Golden Knights',OTT='Ottawa Senators',BOS='Boston Bruins',TBL='Tampa Bay Lightning',PIT='Pittsburgh Penguins',FLA='Florida Panthers',CGY='Calgary Flames',NYI='New York Islanders',MIN='Minnesota Wild',CBJ='Columbus Blue Jackets',WPG='Winnipeg Jets',STL='St. Louis Blues',UTA='Utah Mammoth',NSH='Nashville Predators',VAN='Vancouver Canucks',WSH='Washington Capitals',SEA='Seattle Kraken',NYK='New York Knicks',CHA='Charlotte Hornets',ORL='Orlando Magic',IND='Indiana Pacers',WAS='Washington Wizards')

def team_name(code,league):
    return 'Chicago Blackhawks' if code=='CHI' and league=='NHL' else 'Chicago Bulls' if code=='CHI' else names[code]

def decimal(a):return 1+a/100 if a>0 else 1+100/abs(a)
def american(t):return int(t.replace('−','-'))
def pct(p):return f'{p*100:.2f}%'
def num(p):return f'{p:.6f}'
def sign(x):return f'{x:+g}'
def slug_code(code):return {'TBL':'TB','NYI':'NY','NYK':'NY','WSH':'WAS'}.get(code,code)
def read_board(n,league,away,home):
    for source in observations[:3]:
        for g in source['games']:
            title=' '.join(g['title'].split())
            an=team_name(away,league).split()[-1];hn=team_name(home,league).split()[-1]
            if f'{slug_code(away)} ' in title and f'{slug_code(home)} ' in title and an in title and hn in title:
                assert len(g['rows'])==6
                # The displayed main markets each contain exactly two opposing sides.
                data={'source':source['url'],'observedAt':source['fetchedAt'],'sourceGeneratedAt':source['sourceGeneratedAt'],'displayStart':g['displayStart']}
                for key,rows in [('moneyline',g['rows'][:2]),('handicap',g['rows'][2:4])]:
                    by_side={}
                    for r in rows:
                        side='away' if r['label'].startswith(slug_code(away)+' ') else 'home'
                        by_side[side]={'team':away if side=='away' else home,'american':american(r['american']),
                            'line':float(r['label'].rsplit(' ',1)[1]) if key=='handicap' else 0}
                    assert set(by_side)=={'away','home'}
                    data[key]=by_side
                data['total']={'line':float(g['rows'][4]['label'].split()[-1]),'over':american(g['rows'][4]['american']),'under':american(g['rows'][5]['american'])}
                return data
    raise ValueError(('missing event',n))

def forecast(n,league,away,home,selected_away,line):
    hockey=league=='NHL';key='srs' if hockey else 'net'
    a,h=inputs[league.lower()][away],inputs[league.lower()][home]
    edge,sd=(.2,2.6) if hockey else (2,12)
    mu=screen.margin(a,h,key,20,edge)
    p=screen.probability(mu,selected_away,line,sd)
    shifts=[-.35,0,.35] if hockey else {12:[-2,0],13:[-1.5,0,1.5],14:[0,3]}[n]
    if n in (4,9,11):shifts=sorted(set(shifts+[-.75,.75]))
    av=[a[key]];hv=[h[key]]
    if hockey:
        av=sorted(set(av+[evidence['ratingSnapshot']['nhlSrs'][away]]))
        hv=sorted(set(hv+[evidence['ratingSnapshot']['nhlSrs'][home]]))
    cases=[]
    for prior,hedge,sigma,shift,ar,hr in itertools.product([10,20,30],[.1,.2,.3] if hockey else [1,2,3],[2.3,2.6,3] if hockey else [11,12,15],shifts,av,hv):
        ma=screen.margin(dict(a,**{key:ar}),dict(h,**{key:hr}),key,prior,hedge)+shift
        cases.append(screen.probability(ma,selected_away,line,sigma))
    return p,[min(cases),max(cases)],{'awayMarginCentral':mu,'awayMarginShifts':shifts,'scenarios':len(cases),'inputVariants':{'away':av,'home':hv}}

def outcome_why(team,line,kind,league,away,home):
    # Each explanation describes its own outcome; numerical inference remains separate from a factual team rating.
    a,h=inputs[league.lower()][away],inputs[league.lower()][home];key='srs' if league=='NHL' else 'net'
    r=a[key] if team==away else h[key];other=h[key] if team==away else a[key]
    strength='stronger' if r>other else 'weaker'
    location='away' if team==away else 'home'
    if kind=='moneyline':
        return f'{team} outright: {strength} inherited adjusted strength and the declared home edge enter the win-margin screen; this {location} win is a conditional inference.'
    if line>0:
        return f'{team} {sign(line)}: the cushion permits a narrow loss despite {strength} inherited adjusted strength; the normal-margin screen estimates the probability of covering this exact line.'
    return f'{team} {sign(line)}: requires a winning margin exceeding {abs(line):g} {"goals" if league=="NHL" else "points"}; {strength} inherited adjusted strength alone does not establish a cover or value.'

def comparison(label,pair,line,board):
    odds=[decimal(x) for x in pair];q=[1/x for x in odds];z=sum(q)
    return {'market':label,'line':line,'period':'full-game','book':'DraftKings Sportsbook (national DK Network display)',
        'observedAt':board['observedAt'],'url':board['source'],'decimal':odds,'implied':q,'overround':z-1,'marginFree':[v/z for v in q],
        'order':['away','home'] if label!='total' else ['over','under'],'executable':False}

def calculate():
    now=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
    reports=[]
    for n,league,away,home,espn,start,_ in screen.EVENTS:
        b=read_board(n,league,away,home);fact=evidence['facts'][n-1];hockey=league=='NHL'
        unit='goals' if hockey else 'points';sport=league.lower();eid=f'{sport}:espn:{espn}'
        settling=('Full game including OT; shootout winner receives one settlement goal; completed-game win/loss, no push.' if hockey else 'Full game including all OT; completed-game win/loss, no push on half-point spreads.')
        risks=['Uncalibrated margin model; interval is a scenario envelope, not a confidence interval or a proven lower bound.',
          'Executable local odds, local availability and jurisdiction-specific settlement were not observed.',
          'ESPN event identifier is supplied and unverified; DK lists a start ten minutes after the brief.',
          fact['limitation']]
        if hockey:risks.append('Discrete goal margins, empty nets, goalie selection and final lineups are not explicitly modeled.')
        else:risks.append('A 100-possession game approximation has no team-specific pace or calibrated player-minute adjustment.')
        if n==8:risks.append('Jets club start 7 p.m. Manitoba time implies 01:00 UTC; brief/league roundup say 00:00 UTC and DK says 00:10 UTC. Conflict unresolved.')
        if n==11:risks.append('Seattle season records conflict (14-13-2 versus 14-12-3); supplied 02:30 UTC is supported by club title while DK displays 02:40 UTC.')
        markets=[];comparisons=[];candidates=[]
        for kind in ['moneyline','handicap']:
            label='moneyline' if kind=='moneyline' else 'puck line' if hockey else 'spread'
            mid=f'{eid}:{kind}:full-game';outcomes=[]
            comp=comparison(label,[b[kind][s]['american'] for s in ['away','home']],None if kind=='moneyline' else [b[kind][s]['line'] for s in ['away','home']],b)
            comparisons.append(comp)
            for j,side in enumerate(['away','home']):
                quote=b[kind][side];team=quote['team'];line=quote['line'];p,interval,scenarios=forecast(n,league,away,home,side=='away',line)
                odd=decimal(quote['american']);oi=f'{mid}:{team.lower()}';why=outcome_why(team,line,kind,league,away,home)
                o={'id':oi,'label':team_name(team,league),'teamCode':team,'line':None if kind=='moneyline' else line,'p':p,'interval':interval,'why':why,
                    'price':{'decimal':odd,'book':comp['book'],'observedAt':b['observedAt'],'url':b['source'],'american':quote['american'],
                      'scope':'national display; executable local price not observed','sourceGeneratedAt':b['sourceGeneratedAt']},
                    'breakEven':1/odd,'ev':p*odd-1,'conservativeEv':interval[0]*odd-1,'marginFree':comp['marginFree'][j],
                    'scenarioDetails':scenarios,'settle':{'win':p,'push':0,'halfWin':0,'halfLoss':0,'loss':1-p}}
                outcomes.append(o);candidates.append((interval[0],1,float('-inf'),mid,oi))
            markets.append({'id':mid,'kind':kind,'label':label,'line':None if kind=='moneyline' else b[kind]['away']['line'],'lineConvention':'away handicap; each outcome also records its own signed line',
                'unit':'result' if kind=='moneyline' else unit,'period':'full-game','settlement':settling,'outcomes':outcomes,
                'mostLikely':max(outcomes,key=lambda o:o['p'])['id'],'bestValue':None,'confidence':'LOW',
                'evidenceQuality':'limited: observed national prices and dated team inputs; no calibrated model or local execution verification',
                'verdict':'probability-only','supporting':[{'kind':'model-inference','text':'Inherited adjusted strengths, shrunk for sample size, support a conditional margin comparison.'},
                  {'kind':'dated-fact','text':fact['fact'],'url':fact['url']}],
                'opposing':[{'text':fact['limitation'],'url':fact['url']}],'risks':risks,
                'highestCentralScreenEvOutcomeId':max(outcomes,key=lambda o:o['ev'])['id']})
        total=comparison('total',[b['total']['over'],b['total']['under']],b['total']['line'],b);comparisons.append(total)
        # Rank all four modeled outcomes, not only the earlier contributors' chosen pairs.
        candidates.sort(reverse=True)
        primary=candidates[0];alt=candidates[1]
        def get(c):return next(o for m in markets for o in m['outcomes'] if o['id']==c[4])
        po,ao=get(primary),get(alt)
        primary_why=f'Highest minimum full-win screen probability ({po["interval"][0]:.6f}) among the four observed moneyline/handicap outcomes; risk and value remain separate.'
        alt_why=f'Runner-up by the same minimum-probability rule ({ao["interval"][0]:.6f}); {ao["why"]}'
        coverage=[{'market':'moneyline','status':'analysed','reason':'Both same-book opposing sides observed; probabilities, scenario bounds, implied and margin-free probabilities, central and conservative screen EV calculated.','url':b['source']},
          {'market':'puck line' if hockey else 'spread','status':'analysed','reason':'Both standard half-point sides observed; all four modeled candidates ranked.','url':b['source']},
          {'market':'total','status':'analysed','reason':f'Observed {b["total"]["line"]:g} {unit}, both prices and complete margin-free pair; no total-distribution evidence, forecast or EV.','url':b['source']}]
        for mk in (['team totals','player goals','player assists','player points','player shots'] if hockey else ['player points','player rebounds','player assists']):
            coverage.append({'market':mk,'status':'unavailable','reason':'Event-specific line/price and a validated usage/goalie or minutes distribution not observed on the checked public main board; no selection forced.','url':b['source']})
        if hockey:coverage.append({'market':'BTTS','status':'excluded','reason':'NHL BTTS is explicitly excluded by the brief.','url':None})
        coverage.append({'market':'DNB / whole / quarter / Asian lines','status':'excluded','reason':'No such line evaluated; win/half-win/push/half-loss/loss components unavailable, so no EV or BET for those markets.','url':None})
        old=prior_outcomes[n-1]['outcomes'];oldp=old[0];olda=old[1]
        disagreements=[f'Stage 1 reference choices were not restricted to observed lines; Stage 2 choices were not ranked by the minimum-probability rule.',
          f'Stage 2 primary {oldp["team"]} {oldp["market"]} {sign(oldp["line"])}; final primary {po["teamCode"]} {next(m["label"] for m in markets if m["id"]==primary[3])} {"no line" if po["line"] is None else sign(po["line"])}.',
          'All stages agree on NO BET; central positive screen EV cannot establish validated value.']
        oldb=earlier[n-1]
        for mk in ['moneyline','handicap','total']:
            previous=oldb[mk]
            current=({s:b[mk][s]['american'] for s in ['away','home']} if mk=='moneyline' else {s:{'line':b[mk][s]['line'],'american':b[mk][s]['american']} for s in ['away','home']} if mk=='handicap' else b['total'])
            if current!=previous:disagreements.append(f'Board snapshot differs for {mk}: earlier {json.dumps(previous,sort_keys=True)}; final {json.dumps(current,sort_keys=True)}. Access-path/cache differences prevent inferring chronological movement.')
        if n==4:disagreements.append('New Pastrnak IR announcement was absent from Stage 1; added +/-0.75-goal stress rather than inventing a measured injury impact.')
        if n in (9,11):disagreements.append('Widened margin stress to +/-0.75 goals for unresolved multi-player availability; not a calibrated impact estimate.')
        if n==13:disagreements.append('An intermediate web-tool view displayed CHI +7.5; the captured direct 16:45:13 UTC board displayed +8.5. Final probabilities and prices use only the latter complete snapshot.')
        if n==8:disagreements.append('Jets club time conflicts by one hour with supplied/league start, beyond the ten-minute DK display offset.')
        source_stats=inputs['nhl_source'] if hockey else inputs['nba_source']
        sources=[{'url':b['source'],'fetchedAt':b['observedAt'],'kind':'first-party-national-odds-display'},
          {'url':source_stats,'fetchedAt':evidence['ratingSnapshot']['fetchedAt'] if hockey else observations[-1]['fetchedAt'],'kind':'indexed-secondary-statistics' if hockey else 'secondary-adjusted-statistics'},
          {'url':fact['url'],'fetchedAt':fact['fetchedAt'],'kind':fact['access']},
          {'url':evidence['rules']['url'],'fetchedAt':evidence['rules']['fetchedAt'],'kind':evidence['rules']['kind']}]
        report={'schema':'imd-picks.report/5','reportId':f'final-20261210-{n:02d}-{espn}','modelVersion':'stage1-normal-margin+stage3-scenario-review/1.0','createdAt':now,
          'event':{'id':eid,'sport':sport,'name':f'{team_name(away,league)} at {team_name(home,league)}','start':f'2026-12-11T{start}:00Z',
            'participants':[{'id':f'{sport}:team:{t.lower()}','name':team_name(t,league)} for t in [away,home]],'identifierVerification':'ESPN ID supplied, not independently verified; participant IDs are report-local sport/team abbreviations.',
            'sourceDisplayedStart':b['displayStart'],'startVerification':'Supplied schedule retained; discrepancies appear under risks.'},
          'markets':markets,'coverage':coverage,'primary':{'marketId':primary[3],'outcomeId':primary[4],'tier':'no-bet','why':primary_why},
          'alternatives':[{'rank':2,'marketId':alt[3],'outcomeId':alt[4],'tier':'no-bet','why':alt_why}],
          'eventVerdict':'NO BET','overallRisk':'HIGH','sources':sources,
          'agents':[{'role':'Stage 1 statistics specialist','model':'GPT-6 / Codex (self-reported in accepted handoff)','participated':True,'summary':'Accepted statistics handoff and reproducible screening inputs reviewed; no claim of a new run.'},
            {'role':'Stage 2 markets specialist','model':'GPT-6 / Codex (self-reported in accepted handoff)','participated':True,'summary':'Accepted market-board handoff reviewed; no claim of a new run.'},
            {'role':'Stage 3 final intelligence reviewer','model':'GPT-6 / Codex','participated':True,'summary':'This run: fresh board capture, dated source checks, scenario ranking, disagreement log and native artifact validation.'}],
          'timing':'pre-event','disclaimer':'Conditional research forecasts only. No guaranteed outcomes or profits. No wagers placed. Screen probabilities and EV are uncalibrated; local executable price not observed.',
          'marketComparisons':comparisons,'decisiveCheck':fact,'disagreements':disagreements,
          'candidateRanking':[{'marketId':c[3],'outcomeId':c[4],'lowerFullWinProbability':c[0],'verifiedValue':None} for c in candidates],
          'valueDecision':'No verified value. Positive conservative screen EV is necessary but not sufficient; evidence, availability and local-rule gates also required.',
          'evidenceAndLimitation':evidence['eventNotes'][str(n)]['twoSentences'],
          'counterEvidence':evidence['eventNotes'][str(n)]['counterEvidence'],
          'inputEvidence':{'away':dict(inputs[league.lower()][away]),'home':dict(inputs[league.lower()][home]),'url':source_stats}}
        reports.append(report)
    return {'schema':'imd-picks.report/5','briefVersion':'imd-picks-brief/8.2.1','reports':reports,
      'review':{'startedAt':evidence['reviewStartedAt'],'createdAt':now,'budgetMinutes':18,'validationReserveMinutes':4,
        'ranking':'Descending minimum enumerated full-win probability; tie by evidence then verified conservative value; no ties occurred.',
        'calibration':'Brief-provided 2 wins, 0 losses and 93 void/no-picks is tiny selected calibration context only; never an input or claim of validated skill.',
        'timestampConvention':evidence['timestampConvention']}}

def find_outcome(r,ref):
    m=next(m for m in r['markets'] if m['id']==ref['marketId']);return m,next(o for o in m['outcomes'] if o['id']==ref['outcomeId'])
def selection(o):return o['label']+('' if o['line'] is None else ' '+sign(o['line']))
def render(bundle):
    out=['# IMD PICKS — final intelligence review','',
      f'Review started {bundle["review"]["startedAt"]}; report generated {bundle["review"]["createdAt"]}. All times UTC unless a source display explicitly says otherwise. **14 events; all NO BET; confidence LOW; overall risk HIGH.**','',
      'This review checks both accepted handoffs, [statistics](../specialist-stats.md) and [markets](../specialist-markets.md), and records disagreements below. One assistant performed each of the three recorded stages; earlier stages are inherited work, and no new parallel agents, independent forecasters or consensus vote ran. “Swarm %” in the required table means the single inherited statistical screen, not a vote or validated ensemble.','',
      'The final prices come from complete direct public-board captures at **2026-12-10T16:45:13Z**, with server generation at 16:44:09–10 UTC; intermediate web views differed. These are DraftKings Network national display quotes attributed to DraftKings Sportsbook; **local executable price and availability: not observed**. Both sides in each margin-free comparison come from the same book, market, line, period and captured page; no cross-book synthesis is used. [NHL board](https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg=42133&itm_content=NHL&tb_edate=n7days&tb_page=1), [NHL page 2](https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg=42133&itm_content=NHL&tb_edate=n7days&tb_page=2), [NBA board](https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg=42648&tb_edate=n7days&tb_page=1).','',
      'The central model is retained from Stage 1: shrink adjusted strength by n/(n+20), subtract home edge 0.2 NHL goals or 2 NBA points, then use a normal margin with standard deviation 2.6 goals or 12 points. NHL SRS/sample inputs are inherited from [Hockey-Reference](https://www.hockey-reference.com/leagues/NHL_2027.html); NBA net ratings are from [Read the Game](https://readthegame.com/today?ratings=adjusted), with cutoffs Dec 6–7. Fresh indexed SRS values differing by hundredths are added as sensitivity variants, preserving the earlier central inputs. No team-specific pace, calibrated injury adjustment or explicit discrete hockey score distribution was fitted.','',
      'Ranking uses the minimum full-win probability across the Stage 1 prior/home-edge/variance/availability grid at each actually observed line. Boston, Utah and Seattle add illustrative ±0.75-goal stress for unresolved absences; no measured player effect is claimed. Intervals are **scenario envelopes**, not statistical confidence intervals, calibrated probabilities or proven bounds over every possible lineup. All four moneyline/handicap sides compete; totals and props cannot win the ranking without a supported distribution. Ties would use evidence then verified conservative value; none occurred.','',
      'For each priced outcome implied=1/decimal; proportional margin removal qᵢ=(1/oᵢ)/Σ(1/o); central EV=p×o−1 and conservative screen EV=p_low×o−1. Margin-free market probabilities are a price benchmark, not independent predictive evidence. Every ordinary completed-game market below is binary; settle split is win/push/halfWin/halfLoss/loss. Voids/postponements are outside those conditional completed-game probabilities. No whole/quarter/DNB/Asian forecast is made; without all settlement components there is no EV or bet for them.','',
      'OT and settlement: full-game NHL includes OT; a shootout win adds one settlement goal. Full-game two-way NBA moneyline and spreads include all OT. Every evaluated handicap is a half-point, so completed games cannot push. The reference is [DraftKings Kansas rules, printed pp. 47 and 115](https://boothillcasino.com/wp-content/uploads/2026/10/KS-DKE-House-Rules-v13.0-EN-CLEAN-9.2.26.pdf); the local contract and jurisdiction remain unverified.','',
      'BET requires adequate evidence, verified executable price/availability/settlement and positive conservative EV. Then HIGH PROBABILITY requires p≥0.65 and EV≥+1%; BEST VALUE requires p≥0.40 and EV≥+3%. Otherwise retain forecasts under NO BET. The supplied 2–0 record, 93 void/no-picks, and mean stated p of 73.2% are calibration context only, with too little selected settlement history to establish predictive reliability.','']
    for n,r in enumerate(bundle['reports'],1):
        pm,po=find_outcome(r,r['primary']);am,ao=find_outcome(r,r['alternatives'][0]);fact=r['decisiveCheck']
        out += [f'## {n}. {r["event"]["name"]}','',f'{r["event"]["id"]} · supplied start **{r["event"]["start"]}** · source start {r["event"]["sourceDisplayedStart"]}. ESPN ID unverified.','',
          f'**Primary prediction** (BEST PICK #1): **{pm["label"]}, {selection(po)}, line {"none" if po["line"] is None else sign(po["line"])}, full game**. Forecast retained; not a bet recommendation.','',
          f'**Alternative**: runner-up **{am["label"]}, {selection(ao)}, line {"none" if ao["line"] is None else sign(ao["line"])}, full game**. {r["alternatives"][0]["why"]}','',
          '**Tier**: NO BET (primary and alternative).','',
          f'**Probability**: primary **{num(po["p"])}**, interval **[{num(po["interval"][0])}, {num(po["interval"][1])}]**; alternative **{num(ao["p"])}**, interval **[{num(ao["interval"][0])}, {num(ao["interval"][1])}]** (0–1; scenario envelopes).','',
          '**Confidence**: LOW. **Risks**: '+ ' '.join(r['overallRisk']+': '+risk if j==0 else risk for j,risk in enumerate(pm['risks'])),'',
          f'**Why**: {r["primary"]["why"]} It beats the other modeled sides on this criterion; totals, team totals and props lack the required distribution evidence.','',
          f'**Evidence and limitation**: {r["evidenceAndLimitation"]}','',
          f'**Decisive check**: {fact["fact"]} Dated {fact["publishedDate"]}; observed at batch checkpoint {fact["fetchedAt"]} via {fact["access"]}. Short source extract: “{fact["quote"]}”. [Dated source]({fact["url"]}).','',
          f'**Counter-evidence**: {r["counterEvidence"]} The opposing price-implied probabilities below also show where this uncalibrated screen disagrees with the market.','',
          '**Markets checked**: '+'; '.join(f'{c["market"]}: {c["status"]}, {c["reason"]}'+(f' [source]({c["url"]})' if c['url'] else ' (brief exclusion; no source URL applicable)') for c in r['coverage'])+'.','',
          '| Market | Selection | Period | Line | Unit | Settlement | Settle split | Swarm % | Book | Decimal | Observed UTC | Source | Confidence | Evidence | Verdict | Why |',
          '|---|---|---|---|---|---|---|---:|---|---:|---|---|---|---|---|---|']
        for m in r['markets']:
            for o in m['outcomes']:
                role=' #1' if o['id']==po['id'] else ' runner-up' if o['id']==ao['id'] else ''
                out.append(f'| {m["label"]} | {o["label"]}{role} | {m["period"]} | {"none" if o["line"] is None else sign(o["line"])} | {m["unit"]} | {"OT + shootout decision goal" if r["event"]["sport"]=="nhl" else "all OT"}; conditional completed game | {num(o["p"])}/0/0/0/{num(1-o["p"])} | {pct(o["p"])} | {o["price"]["book"]} | {o["price"]["decimal"]:.9f} | {o["price"]["observedAt"]} | [board]({o["price"]["url"]}) | LOW | inherited adjusted-strength screen; dated context above | probability-only; NO BET | {o["why"]} |')
        out += ['', '**Price/value audit** (EV per unit stake; screen arithmetic only; executable price not observed):','',
          '| Selection | p interval | Implied | Same-book margin-free | Model minus margin-free | Central EV | Conservative EV |','|---|---|---:|---:|---:|---:|---:|']
        for m in r['markets']:
            for o in m['outcomes']:
                out.append(f'| {selection(o)} | {num(o["p"])} [{num(o["interval"][0])}, {num(o["interval"][1])}] | {pct(o["breakEven"])} | {pct(o["marginFree"])} | {(o["p"]-o["marginFree"])*100:+.2f} pp | {o["ev"]:+.6f} | {o["conservativeEv"]:+.6f} |')
        out += ['', '**Complete same-book comparisons** (away/home; total over/under). Proportional removal is one margin convention, not a unique fair probability.','',
          '| Market/line | Decimal pair | Implied pair | Overround | Margin-free pair |','|---|---|---|---:|---|']
        for c in r['marketComparisons']:
            out.append(f'| {c["market"]} / {c["line"]} | {c["decimal"][0]:.9f} / {c["decimal"][1]:.9f} | {pct(c["implied"][0])} / {pct(c["implied"][1])} | {pct(c["overround"])} | {pct(c["marginFree"][0])} / {pct(c["marginFree"][1])} |')
        out += ['', '**Disagreements**: '+' '.join(r['disagreements']),'',
          '**Sources**: '+'; '.join(f'[{s["kind"]}]({s["url"]}) (fetched/checkpoint {s["fetchedAt"]})' for s in r['sources'])+'.','',
          f'**Verdict** (event): **NO BET**. Primary central EV {po["ev"]:+.6f}; conservative screen EV {po["conservativeEv"]:+.6f}. No verified executable value; evidence and local contract gates remain unmet.','']
    ranking=sorted(bundle['reports'],key=lambda r:find_outcome(r,r['primary'])[1]['interval'][0],reverse=True)
    out += ['## Summary','','Events ranked strongest first by the minimum enumerated full-win probability, not expected profit or confidence:','',
      '| Rank | Event # | Primary forecast | p | Lower scenario p | Conservative EV | Verdict |','|---:|---:|---|---:|---:|---:|---|']
    for rank,r in enumerate(ranking,1):
        m,o=find_outcome(r,r['primary']);n=bundle['reports'].index(r)+1
        out.append(f'| {rank} | {n} | {selection(o)} {m["label"]} | {num(o["p"])} | {num(o["interval"][0])} | {o["conservativeEv"]:+.6f} | NO BET |')
    out += ['', '**Overall risk: HIGH.** Forecast probability, model confidence, downside risk and price value are different. No validated positive conservative edge or executable local price was established. ESPN IDs remain unverified; all quoted starts differ from the brief by ten minutes, with an additional Jets club one-hour discrepancy. Seattle season records and source schedules conflict; no uncertain lineup is promoted to confirmed.','',
      'Warnings: source pages refresh and web/shell snapshots can differ; observation time is not publication time or guaranteed freshness. Official NHL evidence was available through dated index extracts when direct access returned 403; no restriction was bypassed. The accessible NBA injury report is 15:45 UTC; the later linked report was unavailable. Unsupported team totals and player props remain gaps, NHL BTTS is excluded, and neither a market price nor the supplied small settled record validates this model. No outcomes or profits are guaranteed.','',
      'Local checkpoints: draft opened before computation; both handoffs reviewed; public board and decisive dated facts checked; all four moneyline/handicap sides ranked; complete same-book pairs normalized; native files parsed and cross-checked. The offline validator establishes artifact consistency and arithmetic only, without independent research authority.','',
      '## Parlay','','**NO PARLAY.** None of the legs qualifies for BET. The primary and runner-up can overlap within a game and share lineup, pace, goalie and model uncertainty; they are not independent legs. Across games, shared model error also prevents multiplying these screening probabilities into a supported joint probability. No joint price or probability is asserted, and cross-book odds would not form an executable parlay.','']
    return '\n'.join(out)

if __name__=='__main__':
    bundle=calculate();md=render(bundle)
    # Markdown first, then the corresponding JSON native artifact.
    (ROOT/'artifacts/report.md').write_text(md)
    (ROOT/'artifacts/report.json').write_text(json.dumps(bundle,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    for n,r in enumerate(bundle['reports'],1):
        m,o=find_outcome(r,r['primary']);am,ao=find_outcome(r,r['alternatives'][0])
        print(n,selection(o),m['label'],num(o['p']),[round(x,6) for x in o['interval']],round(o['conservativeEv'],6),'ALT',selection(ao),am['label'])
