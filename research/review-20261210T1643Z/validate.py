"""Independent artifact checks; establishes local integrity, not research truth."""
import datetime
import hashlib
import json
import math
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
RUN=Path(__file__).resolve().parent

def close(a,b,tol=1e-10):
    assert abs(a-b)<=tol,(a,b,tol)
def iso(s):
    assert s.endswith('Z'),s
    return datetime.datetime.fromisoformat(s.replace('Z','+00:00'))
def finite(x):return isinstance(x,(int,float)) and math.isfinite(x)
def validate():
    raw=(ROOT/'artifacts/report.json').read_text()
    def no_constant(value):raise ValueError('Non-JSON numeric constant '+value)
    j=json.loads(raw,parse_constant=no_constant)
    md=(ROOT/'artifacts/report.md').read_text()
    assert j['schema']=='imd-picks.report/5'
    assert j['briefVersion']=='imd-picks-brief/8.2.1'
    assert len(j['reports'])==14
    assert j['review']['budgetMinutes']==18 and j['review']['validationReserveMinutes']>=3.6
    chunks=re.split(r'^## (\d+)\. ',md,flags=re.M)
    assert len(chunks)==29
    sections={int(chunks[i]):chunks[i+1].split('\n## Summary')[0] for i in range(1,len(chunks),2)}
    expected_ids=[f'nhl:espn:{n}' for n in range(401892894,401892905)]+[f'nba:espn:{n}' for n in range(401937107,401937110)]
    snapshots=json.loads((RUN/'observations.json').read_text())[:3]
    previous=json.loads((ROOT/'research/stats-20261210T162210Z/probabilities.json').read_text())['events']
    inherited_matches=0
    assert [r['event']['id'] for r in j['reports']]==expected_ids
    seen=set();outcome_count=0
    now=datetime.datetime.now(datetime.timezone.utc)
    labels=['Primary prediction','Alternative','Tier','Probability','Confidence','Risks','Why','Counter-evidence','Markets checked','Sources','Verdict']
    for n,r in enumerate(j['reports'],1):
        section=sections[n]
        assert section.startswith(r['event']['name']+'\n')
        assert r['schema']==j['schema'] and r['reportId'] not in seen
        seen.add(r['reportId'])
        assert iso(r['createdAt'])<iso(r['event']['start']) and iso(r['createdAt'])<=now
        assert r['timing']=='pre-event' and r['eventVerdict']=='NO BET'
        assert r['overallRisk']=='HIGH'
        assert len(r['agents'])==3 and all(a['participated'] is True for a in r['agents'])
        assert len({a['role'] for a in r['agents']})==3
        assert len(r['event']['participants'])==2
        assert len(r['markets'])==2
        for label in labels:assert f'**{label}**' in section,(n,label)
        assert '**Tier**: NO BET' in section and '**Confidence**: LOW' in section
        assert '**Verdict** (event): **NO BET**' in section
        assert r['event']['start'] in section and r['event']['id'] in section
        for source in r['sources']:
            assert source['url'].startswith('https://') and source['kind']
            assert iso(source['fetchedAt'])<=iso(r['createdAt'])
        fact=r['decisiveCheck']
        assert fact['publishedDate'] and fact['quote'] and fact['url'] in section
        assert fact['quote'] in section and iso(fact['fetchedAt'])<iso(r['event']['start'])
        table=section.split('| Market | Selection | Period | Line | Unit | Settlement | Settle split | Swarm % | Book | Decimal | Observed UTC | Source | Confidence | Evidence | Verdict | Why |\n',1)[1].split('\n\n',1)[0].splitlines()[1:]
        assert len(table)==4
        rows=[[v.strip() for v in line.strip().strip('|').split('|')] for line in table]
        assert all(len(row)==16 for row in rows)
        audit=section.split('| Selection | p interval | Implied | Same-book margin-free | Model minus margin-free | Central EV | Conservative EV |\n',1)[1].split('\n\n',1)[0].splitlines()[1:]
        assert len(audit)==4
        audits=[[v.strip() for v in line.strip().strip('|').split('|')] for line in audit]
        k=0;all_outcomes={};rank=[]
        for m in r['markets']:
            assert m['confidence']=='LOW' and m['verdict']=='probability-only'
            assert m['period']=='full-game' and 'OT' in m['settlement']
            assert m['bestValue'] is None
            assert len(m['outcomes'])==2
            close(sum(o['p'] for o in m['outcomes']),1)
            assert m['mostLikely']==max(m['outcomes'],key=lambda o:o['p'])['id']
            close(m['outcomes'][0]['interval'][0]+m['outcomes'][1]['interval'][1],1)
            close(m['outcomes'][0]['interval'][1]+m['outcomes'][1]['interval'][0],1)
            for o in m['outcomes']:
                outcome_count+=1
                assert o['id'] not in seen;seen.add(o['id'])
                all_outcomes[o['id']]=(m,o)
                row=rows[k];au=audits[k];k+=1
                assert row[0]==m['label'] and row[2]==m['period'] and row[4]==m['unit']
                assert row[1].removesuffix(' #1').removesuffix(' runner-up')==o['label']
                assert row[3]==('none' if o['line'] is None else f'{o["line"]:+g}')
                assert row[8]==o['price']['book']
                close(float(row[9]),o['price']['decimal'],1e-9)
                assert row[10]==o['price']['observedAt'] and o['price']['url'] in row[11]
                assert row[12]==m['confidence'] and row[14]=='probability-only; NO BET'
                assert row[15]==o['why']
                assert finite(o['p']) and 0<o['interval'][0]<=o['p']<=o['interval'][1]<1
                assert finite(o['price']['decimal']) and o['price']['decimal']>1
                assert iso(o['price']['observedAt'])<=iso(r['createdAt'])
                a=o['price']['american'];d=1+a/100 if a>0 else 1+100/abs(a)
                close(d,o['price']['decimal']);close(o['breakEven'],1/d)
                # Check each transmitted price against the independently retained public-board transcription.
                source=next(s for s in snapshots if s['url']==o['price']['url'])
                assert source['fetchedAt']==o['price']['observedAt']
                alias={'TBL':'TB','NYI':'NY','NYK':'NY','WSH':'WAS'}.get(o['teamCode'],o['teamCode'])
                last_word={'VGK':'Golden Knights','CBJ':'Blue Jackets'}.get(o['teamCode'],o['label'].split()[-1])
                quote_label=alias+' '+last_word+('' if o['line'] is None else f' {o["line"]:+g}')
                quote_rows=[q for game in source['games'] for q in (game['rows'][:2] if m['kind']=='moneyline' else game['rows'][2:4]) if q['label']==quote_label]
                assert len(quote_rows)==1,(n,quote_label)
                assert int(quote_rows[0]['american'].replace('−','-'))==a
                for old in previous[n-1]['outcomes']:
                    if old['team']==o['teamCode'] and old['handicap']==(o['line'] or 0):
                        close(o['p'],old['p_full_win']);inherited_matches+=1
                close(o['ev'],o['p']*d-1);close(o['conservativeEv'],o['interval'][0]*d-1)
                s=o['settle'];assert set(s)=={'win','push','halfWin','halfLoss','loss'}
                close(sum(s.values()),1);close(s['win'],o['p'])
                close(s['win']*(d-1)+s['halfWin']*(d-1)/2-s['halfLoss']/2-s['loss'],o['ev'])
                close(float(row[6].split('/')[0]),o['p'],5.1e-7)
                close(float(row[7].removesuffix('%'))/100,o['p'],5.1e-5)
                assert f'{o["p"]:.6f} [{o["interval"][0]:.6f}, {o["interval"][1]:.6f}]'==au[1]
                close(float(au[5]),o['ev'],5.1e-7);close(float(au[6]),o['conservativeEv'],5.1e-7)
                rank.append((o['interval'][0],m['id'],o['id']))
            close(sum(o['settle']['win']+o['settle']['halfWin'] for o in m['outcomes'])+m['outcomes'][0]['settle']['push'],1)
        rank.sort(reverse=True)
        assert len({x[0] for x in rank})==4,'Unexpected tie needs evidence/value adjudication'
        assert r['primary']['outcomeId']==rank[0][2]
        assert len(r['alternatives'])==1 and r['alternatives'][0]['outcomeId']==rank[1][2]
        for role,ref in [('primary',r['primary']),('alternative',r['alternatives'][0])]:
            m,o=all_outcomes[ref['outcomeId']]
            assert ref['marketId']==m['id'] and ref['tier']=='no-bet' and ref['why']
            inline=section.split('**Primary prediction**' if role=='primary' else '**Alternative**',1)[1].split('\n',1)[0]
            assert o['label'] in inline and m['label'] in inline
            assert ('line none' if o['line'] is None else f'line {o["line"]:+g}') in inline
            assert o['conservativeEv']<0
        pm,po=all_outcomes[r['primary']['outcomeId']];am,ao=all_outcomes[r['alternatives'][0]['outcomeId']]
        probability=section.split('**Probability**: ',1)[1].split('\n',1)[0]
        assert f'primary **{po["p"]:.6f}**, interval **[{po["interval"][0]:.6f}, {po["interval"][1]:.6f}]**' in probability
        assert f'alternative **{ao["p"]:.6f}**, interval **[{ao["interval"][0]:.6f}, {ao["interval"][1]:.6f}]**' in probability
        assert len(r['candidateRanking'])==4
        assert [x['outcomeId'] for x in r['candidateRanking']]==[x[2] for x in rank]
        for c in r['marketComparisons']:
            assert len(c['decimal'])==len(c['marginFree'])==2
            close(sum(c['marginFree']),1)
            for d,q,v in zip(c['decimal'],c['implied'],c['marginFree']):
                close(q,1/d);close(v,q/sum(c['implied']))
            close(c['overround'],sum(c['implied'])-1)
            assert c['observedAt']==po['price']['observedAt'] and c['book']==po['price']['book'] and not c['executable']
        if r['event']['sport']=='nhl':assert any(c['market']=='BTTS' and c['status']=='excluded' for c in r['coverage'])
        assert len(r['disagreements'])>=3
    assert outcome_count==56
    summary=md.split('## Summary\n',1)[1].split('## Parlay\n',1)[0]
    summary_rows=[x for x in summary.splitlines() if re.match(r'^\| \d+ \|',x)]
    assert len(summary_rows)==14
    floor=[]
    for x in summary_rows:
        parts=[v.strip() for v in x.strip('|').split('|')];n=int(parts[1]);r=j['reports'][n-1]
        o=next(o for m in r['markets'] for o in m['outcomes'] if o['id']==r['primary']['outcomeId'])
        close(float(parts[4]),o['interval'][0],5.1e-7);floor.append(float(parts[4]))
    assert floor==sorted(floor,reverse=True)
    assert '**NO PARLAY.**' in md
    assert 'not observed' in md and 'scenario envelopes' in md and 'no new parallel agents' in md
    assert not re.search(r'192\.88\.99\.|HTTP_PROXY|PRIVATE KEY|api[_-]?key\s*[:=]',raw+md,re.I)
    result={'status':'passed','checkedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'),
      'events':14,'binaryMarkets':28,'outcomes':56,'sameBookCompleteComparisons':42,'markdownJsonOrderedEventsMatch':True,
      'inheritedCentralProbabilitiesMatched':inherited_matches,'allPricesMatchRetainedSourceBoard':True,
      'checks':['Strict JSON parsing and required fields','Ordered event/primary/alternative parity','Market side, signed line, period, p, interval, book, decimal, timestamp, EV and confidence parity',
        'Binary probability/settlement normalization','Independent American conversion and both EV formulas','Margin-free normalization from complete pairs','Robustness ranking and summary order',
        'All sources and observations pre-event','Agent provenance and NO BET gates'],
      'artifacts':{name:hashlib.sha256((ROOT/'artifacts'/name).read_bytes()).hexdigest() for name in ['report.md','report.json']},
      'authority':'Local arithmetic and artifact consistency only; does not independently certify predictive accuracy, source truth or wager execution.'}
    (RUN/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':validate()
