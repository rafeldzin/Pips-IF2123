"""Recompute the timing and node comparisons from the submitted measurements."""
import csv, statistics, math
from pathlib import Path
def read(name):
    with (Path('results')/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
rows=read('results.csv')
trials=read('trials.csv')
assert len(trials)==600 and len({r['id'] for r in rows})==len(rows)==30
for row in rows:
    for solver in ('baseline','gj'):
        t=[a for a in trials if a['id']==row['id'] and a['solver']==solver]
        assert sorted(int(a['repeat']) for a in t)==list(range(1,11))
        assert all(a['valid']=='True' and a['nodes']==row['nodes_'+solver] for a in t)
        for field in ('total_ms','prep_ms'):
            assert statistics.median(float(a[field]) for a in t)==float(row[solver+'_'+field])
        if solver=='gj':
            assert statistics.median(float(a['gj_ms']) for a in t)==float(row['gj_only_ms'])
    b,g=[float(row['nodes_'+k]) for k in ('baseline','gj')]
    assert math.isclose(100*(b-g)/b,float(row['node_reduction_pct']))
    assert float(row['baseline_total_ms'])/float(row['gj_total_ms'])==float(row['speedup'])
for summary in read('summary.csv'):
    level=summary['level']
    subset=[r for r in rows if level in ('all',r['difficulty'])]
    for name in ('speedup','node_reduction_pct'):
        assert statistics.median(float(r[name]) for r in subset)==float(summary['median_'+name])
    print(level, 'median speedup:',summary['median_speedup'])
for key in ('nodes_baseline','nodes_gj','baseline_total_ms','gj_total_ms','additional_fixed'):
    print(key,sum(float(r[key]) for r in rows))
