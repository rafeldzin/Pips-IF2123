"""Import a public Word Tips daily page. Never run the page's JavaScript."""
import argparse, json, re
from datetime import datetime, timezone, timedelta, date
from pathlib import Path
from urllib.request import urlopen

URL = 'https://word.tips/nyt-pips-todays-hints-answers/'
def parse(html):
    m = re.search(r'solutions:\{date:"(\d{4}-\d\d-\d\d)",easy:', html)
    if not m:
        raise ValueError('Daily data missing or site format changed')
    day = date.fromisoformat(m[1]).isoformat()
    result = []
    for level in ('easy','medium','hard'):
        block = html.split('solutions:{date:"'+day+'"',1)[1].split(level+':{',1)[1]
        def field(name):
            return json.JSONDecoder().raw_decode(block.split(name+':',1)[1])[0]
        cells = [[r,c] for r,row in enumerate(field('tiles')) for c,x in enumerate(row) if x is not None]
        labels = field('labels')
        groups = re.findall(r'indices:(\[\[.*?\]\])',block.split('groups:',1)[1].split('colors:',1)[0])
        regions = []
        for group in groups:
            coords = json.loads(group)
            clue, = [labels[r][c] for r,c in coords if labels[r][c] is not None]
            regions.append([str(clue).replace('≠','!='),sorted(cells.index(x) for x in coords)])
        assert len(regions)==sum(x is not None for row in labels for x in row)
        tiles = sorted(sorted(pair) for pair in field('dominoes'))
        item = dict(id=day+'-'+level,date=day,difficulty=level,url=URL,cells=cells,
                    dominoes=tiles,regions=sorted(regions,key=lambda x:x[1]))
        result.append(item)
    return result

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--html',type=Path,help='Saved original HTML from Word Tips')
    p.add_argument('--expect',help='Reject other puzzle dates (YYYY-MM-DD)')
    p.add_argument('--access',help='Original access timestamp for saved HTML, ISO 8601 with timezone')
    a=p.parse_args()
    if a.html and not a.access:
        p.error('Supply --access for a saved page')
    if a.html:
        html=a.html.read_text(encoding='utf8')
        stamp=datetime.fromisoformat(a.access)
        if not stamp.tzinfo: p.error('Include UTC offset')
    else:
        try:
            with urlopen(URL,timeout=25) as page: html=page.read().decode()
        except OSError as err:
            p.error(f'Cannot reach Word Tips ({err}). For the offline sample run python run.py --repeat 10')
        stamp=datetime.now(timezone(timedelta(hours=7)))
    batch=parse(html)
    day=batch[0]['date']
    if a.expect and day!=a.expect: p.error('Page actually contains '+day)
    from solver import check
    for item in batch:
        item['access']=stamp.isoformat(timespec='seconds')
        check(item)
    path=Path('data')/(day+'.json')
    path.parent.mkdir(exist_ok=True)
    if path.exists(): p.error('Already imported '+day)
    path.write_text(json.dumps(batch,indent=2))
    print(path)
