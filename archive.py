"""Optional import from the public Pips2 archive. No JavaScript execution."""
import argparse, html, json
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.request import urlopen
from solver import check, valid

def unpack(encoded):
    tag, value = encoded
    if tag == 1:
        return [unpack(v) for v in value]
    if isinstance(value, dict):
        return {k: unpack(v) for k,v in value.items()}
    return value

def parse(text, day, level, access):
    raw = html.unescape(text).split('"initialPuzzle":',1)
    if len(raw)!=2:
        raise ValueError('Archive markup changed or puzzle missing')
    item = unpack(json.JSONDecoder().raw_decode(raw[1])[0])
    if (item['time'],item['difficulty'],item['from']) != (day,level,'pips'):
        raise ValueError('Archive date, difficulty or source mismatch')
    cells=sorted(v[::-1] for r in item['regions'] for v in r['indices'])
    def index(xy):
        return cells.index(xy[::-1])
    ops={'sum':'','less':'<','greater':'>','equals':'=','unequal':'!=','different':'!='}
    regions=[]
    for r in item['regions']:
        if r['type']=='empty':
            continue
        clue=ops[r['type']]+str(r.get('target',''))
        regions.append([clue,sorted(map(index,r['indices']))])
    p=dict(id=day+'-'+level,date=day,difficulty=level,url=url(day,level),access=access,
           archive_id=item['publicId'],cells=cells,dominoes=sorted(sorted(t) for t in item['dominoes']),
           regions=sorted(regions,key=lambda r:r[1]))
    check(p)
    path=[(index(i),index(j),a,b) for (i,j),(a,b) in zip(item['solution'],item['dominoes'])]
    if not valid(p,path):
        raise ValueError('Archive solution failed validation')
    return p

def url(day,level):
    return f'https://pips2.com/archive?date={day}&difficulty={level}'

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--day',type=int,choices=range(11,21))
    parser.add_argument('--level',choices=['easy','medium','hard'])
    args=parser.parse_args()
    Path('reimport').mkdir(exist_ok=True)
    for file in sorted(Path('study').glob('*.json')):
        old,=json.loads(file.read_text())
        day,level=old['date'],old['difficulty']
        if args.day and int(day[-2:])!=args.day: continue
        if args.level and args.level!=level: continue
        try:
            with urlopen(url(day,level),timeout=45) as response:
                body=response.read().decode()
        except OSError as exc:
            parser.error(f'{exc}. Original inputs are still available offline in study/.')
        now=datetime.now(timezone(timedelta(hours=7))).isoformat(timespec='seconds')
        p=parse(body,day,level,now)
        if dict(p,access=old['access'])!=old:
            raise ValueError('Archive record changed: '+file.name)
        (Path('reimport')/file.name).write_text(json.dumps([p],indent=2))
        print('Matched',p['id'])
