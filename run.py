"""Paired, alternating-order measurements. Run from the project directory."""
import argparse,csv,json,platform,sys
from datetime import datetime
from pathlib import Path
from statistics import median
from html import escape
from solver import solve,check,valid

def save_csv(path,rows):
    with path.open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def render(p,path,label):
    grid={}
    for t,(i,j,a,b) in enumerate(path):
        for k,x in [(i,a),(j,b)]:
            grid[tuple(p['cells'][k])]=f'<td style="background:hsl({t*137%360},70%,86%)">{x}<sub>{chr(65+t)}</sub></td>'
    h,w=map(max,zip(*p['cells']))
    body=''.join('<tr>'+''.join(grid.get((r,c),'<td></td>') for c in range(w+1))+'</tr>' for r in range(h+1))
    return f'<article><h3>{label}</h3><table>{body}</table></article>'

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--data',type=Path,default=Path('study'))
    parser.add_argument('--repeat',type=int,default=10)
    parser.add_argument('--out',type=Path,default=Path('output30'))
    args=parser.parse_args()
    if args.repeat<1: parser.error('repeat must be positive')
    puzzles=[]
    ids=set()
    boards=set()
    for file in sorted(args.data.glob('*.json')):
        for p in json.loads(file.read_text(encoding='utf-8-sig')):
            check(p)
            key=(tuple(map(tuple,p['cells'])),tuple(sorted(tuple(sorted(t)) for t in p['dominoes'])),
                 tuple(sorted((c,tuple(sorted(ix))) for c,ix in p['regions'])))
            if p['id'] in ids or key in boards: parser.error('Duplicate puzzle: '+p['id'])
            ids.add(p['id'])
            boards.add(key)
            puzzles.append(p)
    if not puzzles: parser.error('No input puzzles')
    out=args.out
    if out.exists() or out.with_suffix('.zip').exists():
        parser.error('Output already exists. Pick a new name using --out output30_v2')
    out.mkdir(parents=True,exist_ok=False)
    env=dict(timestamp=datetime.now().astimezone().isoformat(),python=sys.version,os=platform.platform(),
             processor=platform.processor(),repeat=args.repeat)
    (out/'environment.json').write_text(json.dumps(env,indent=2))
    html=['''<!doctype html><meta charset="utf-8"><title>Pips solutions</title>
    <style>body{font:16px system-ui;margin:4%;color:#163247}section{display:flex;flex-wrap:wrap;gap:3rem}
    td{text-align:center;font:bold 22px system-ui;width:46px;height:46px;border-radius:6px}sub{font:11px system-ui;margin-left:3px}</style>
    <h1>Pips solutions</h1>Numbers show pips. Matching letters mark the two halves of each domino.''']
    results=[]
    raw=[]
    for p in puzzles:
        print(p['id'],flush=True)
        clues=[c for c,_ in p['regions']]
        row={k:p.get(k) for k in ('id','date','difficulty','url','access')}
        row.update(cells=len(p['cells']),number_regions=sum(c.isdigit() for c in clues),equal_regions=clues.count('='))
        paths={}
        for g in (False,True):
            path,m=solve(p,g)
            if not valid(p,path): raise ValueError('No valid solution: '+p['id'])
            paths[g]=path
        trials={False:[],True:[]}
        for rep in range(args.repeat):
            for pos,g in enumerate((True,False) if rep%2 else (False,True)):
                path,m=solve(p,g)
                if path!=paths[g] or not valid(p,path): raise ValueError('Invalid or unstable solution')
                trials[g].append(m)
                raw.append(dict(id=p['id'],repeat=rep+1,order=pos+1,solver='gj' if g else 'baseline',
                                nodes=m['nodes'],total_ms=m['total_ms'],prep_ms=m['prep_ms'],gj_ms=m.get('gj_ms'),valid=True))
        html.append('<h2>'+escape(p['id'])+'</h2><section>')
        for g,label in [(False,'baseline'),(True,'gj')]:
            ms=trials[g]
            for key in ('total_ms','prep_ms'):
                row[label+'_'+key]=median(m[key] for m in ms)
            row['nodes_'+label]=ms[0]['nodes']
            row['valid_'+label]=True
            html.append(render(p,paths[g],label))
        html.append('</section>')
        for k in ('equations','initial_fixed','rank','free_variables','rref_fixed','additional_fixed'):
            row[k]=ms[0][k]
        row['gj_only_ms']=median(m['gj_ms'] for m in ms)
        row['node_reduction_pct']=100*(row['nodes_baseline']-row['nodes_gj'])/row['nodes_baseline']
        row['speedup']=row['baseline_total_ms']/row['gj_total_ms']
        results.append(row)
        save_csv(out/'results.csv',results)
        save_csv(out/'trials.csv',raw)
    (out/'solutions.html').write_text(''.join(html),encoding='utf8')
    summary=[]
    for level in ['all']+sorted(set(p['difficulty'] for p in puzzles)):
        subset=[r for r in results if level=='all' or r['difficulty']==level]
        count=sum(r['number_regions']>0 for r in subset)
        summary.append(dict(level=level,puzzles=len(subset),with_number=count,with_number_pct=100*count/len(subset),
                            median_node_reduction_pct=median(r['node_reduction_pct'] for r in subset),
                            median_speedup=median(r['speedup'] for r in subset),
                            total_additional_fixed=sum(r['additional_fixed'] for r in subset)))
    save_csv(out/'summary.csv',summary)
    from zipfile import ZipFile, ZIP_DEFLATED
    with ZipFile(out.with_suffix('.zip'),'x',ZIP_DEFLATED) as z:
        for f in sorted(out.iterdir()):
            z.write(f,f.name)
    print('Done:',out.with_suffix('.zip'))
if __name__=='__main__': main()
