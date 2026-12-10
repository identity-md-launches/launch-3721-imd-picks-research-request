"""Bounded public-source observation; no authentication or access-control workarounds."""
import concurrent.futures
import datetime
import html
import json
import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent

class Text(HTMLParser):
    def __init__(self):
        super().__init__(); self.parts=[]; self.skip=0
    def handle_starttag(self, tag, attrs):
        if tag in ('script','style'): self.skip+=1
    def handle_endtag(self, tag):
        if tag in ('script','style'): self.skip=max(0,self.skip-1)
    def handle_data(self, data):
        if not self.skip and data.strip(): self.parts.append(data.strip())

def plain(s):
    p=Text(); p.feed(s); return '\n'.join(p.parts)

def fetch(task):
    key,url=task
    result={'key':key,'url':url,'attempts':1}
    try:
        with urllib.request.urlopen(url,timeout=12) as r:
            body=r.read().decode('utf-8',errors='replace')
            result['httpStatus']=r.status
        result['fetchedAt']=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
        if key.startswith('board'):
            stamp=re.search('data-generated-at="([^"]+)"',body)
            result['sourceGeneratedAt']=stamp.group(1) if stamp else None
            chunks=re.split(r'<h5\b[^>]*>',body)[1:]
            result['games']=[]
            for chunk in chunks:
                title=plain(chunk.split('</h5>',1)[0])
                if key=='board-nba' and ' '.join(title.split()) not in ('NY Knicks @ CHA Hornets','CHI Bulls @ ORL Magic','IND Pacers @ WAS Wizards'):
                    continue
                end=chunk.find('</h5>')+5
                block=chunk[end:]
                # Every complete game has six selection/price rows on this public main board.
                labels=re.findall(r'class="tb-slipline[^\"]*"[^>]*>(.*?)</div>',block,re.S)
                odds=re.findall(r'class="tb-odd-s[^\"]*"[^>]*>(.*?)</a>',block,re.S)
                time=re.search(r'Thu 12/10[^<]+',block)
                result['games'].append({'title':title,'displayStart':html.unescape(time.group(0)) if time else None,
                    'rows':[{'label':plain(a),'american':plain(b)} for a,b in zip(labels,odds)]})
            result['status']='observed' if result['games'] else 'no-board'
        else:
            t=plain(body)
            # Working copy stays in scratch; deliver only short evidence notes, not complete articles.
            Path('test/scratch',key+'.txt').write_text(t)
            result['status']='observed' if len(t)>1000 and 'verify that you' not in t.lower() else 'limited'
            result['title']=re.sub('<[^>]+>','',re.search('<title[^>]*>(.*?)</title>',body,re.S).group(1)) if '<title' in body else None
    except Exception as e:
        result.update(status='unavailable',error=str(e),fetchedAt=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'))
    return result

if __name__=='__main__':
    boards=[('board-nhl1','https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg=42133&itm_content=NHL&tb_edate=n7days&tb_page=1'),
      ('board-nhl2','https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg=42133&itm_content=NHL&tb_edate=n7days&tb_page=2'),
      ('board-nba','https://dknetwork.draftkings.com/draftkings-sportsbook-betting-splits/?tb_eg=42648&tb_edate=n7days&tb_page=1')]
    articles=[
      ('edm','https://www.nhl.com/oilers/news/topic/game-previews/preview-oilers-at-sabres-12-10-26'),
      ('mtl','https://www.nhl.com/canadiens/news/topic/practice/lines-and-defense-pairings-at-practice-dec-9-2026'),
      ('vgk','https://www.nhl.com/goldenknights/news/topic/morning-skate/morning-skate-report-dec-10-2026'),
      ('tbl','https://www.nhl.com/lightning/news/nuts-bolts-battling-the-bruins-dec-10-2026'),
      ('pit','https://www.nhl.com/penguins/news/topic/game-preview/game-preview-12-10-26-at-florida-panthers'),
      ('nyi','https://www.nhl.com/islanders/news/game-preview-islanders-vs-flames-dec-10-2026'),
      ('cbj','https://www.nhl.com/news/rick-bowness-progressing-from-health-issue-won-t-coach-blue-jackets-on-thursday'),
      ('wpg','https://www.nhl.com/jets/news/topic/jets-news/gameday-blackhawks-at-jets-x7644'),
      ('stl','https://www.nhl.com/blues/news/topic/gameday/preview-blues-at-mammoth-12102026'),
      ('van','https://www.nhl.com/canucks/news/canucks-finish-homestand-with-predators-in-town-on-thursday-night'),
      ('sea','https://www.nhl.com/kraken/news'),
      ('nba','https://readthegame.com/today?ratings=adjusted')]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        result=list(pool.map(fetch,boards+articles))
    (ROOT/'observations.json').write_text(json.dumps(result,indent=2)+'\n')
    for r in result:
        print(r['key'],r['status'],r.get('title',''),r.get('error',''))
        if 'games' in r: print(json.dumps(r,ensure_ascii=False))
