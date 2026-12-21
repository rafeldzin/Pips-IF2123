"""Deterministic domino search, shared by both variants."""
from collections import Counter
from fractions import Fraction
from math import lcm
from time import perf_counter_ns
import re

def check(p):
    cells,tiles=p['cells'],p['dominoes']
    n=len(cells)
    if not n or n!=2*len(tiles) or len(set(map(tuple,cells)))!=n:
        raise ValueError('Duplicate cells or incorrect number of tiles')
    for seq in cells+tiles:
        if len(seq)!=2 or any(type(i)!=int or i<0 for i in seq):
            raise ValueError(seq)
    if any(max(t)>6 for t in tiles): raise ValueError('Pip outside 0..6')
    seen=set()
    for clue,ids in p['regions']:
        if not re.fullmatch(r'=|!=|[<>]?[0-9]+',clue) or not ids: raise ValueError(clue)
        for i in ids:
            if type(i)!=int or not 0<=i<n or i in seen: raise ValueError(('Bad region',i))
            seen.add(i)

def adjacent(a,b):
    return abs(a[0]-b[0])+abs(a[1]-b[1])==1

def inventory(p):
    return Counter(tuple(sorted(t)) for t in p['dominoes'])

def valid(p,path):
    """Independent full-board checks, outside measured time."""
    if path is None: return False
    cells=p['cells']
    board={}
    used=Counter()
    for i,j,a,b in path:
        if i in board or j in board or not adjacent(cells[i],cells[j]): return False
        board[i],board[j]=a,b
        used[tuple(sorted((a,b)))]+=1
    if set(board)!=set(range(len(cells))) or used!=inventory(p): return False
    for clue,ids in p['regions']:
        v=[board[i] for i in ids]
        if clue=='=': ok=len(set(v))==1
        elif clue=='!=': ok=len(set(v))==len(v)
        elif clue.startswith('<'): ok=sum(v)<int(clue[1:])
        elif clue.startswith('>'): ok=sum(v)>int(clue[1:])
        else: ok=sum(v)==int(clue)
        if not ok: return False
    return True

def reduce_rows(rows,n):
    """Gauss-Jordan over rationals. Return integer-scaled RREF rows for fast checks."""
    a=[[Fraction(co.get(i,0)) for i in range(n)]+[Fraction(rhs)] for co,rhs in rows]
    r=0
    for c in range(n):
        k=next((k for k in range(r,len(a)) if a[k][c]),None)
        if k is None: continue
        a[r],a[k]=a[k],a[r]
        pivot=a[r][c]
        a[r]=[v/pivot for v in a[r]]
        for k,row in enumerate(a):
            if k!=r and row[c]:
                a[k]=[x-row[c]*y for x,y in zip(row,a[r])]
        r+=1
    if any(row[-1] for row in a[r:]): raise ValueError('Inconsistent linear system')
    result=[]
    for row in a[:r]:
        d=lcm(*(x.denominator for x in row))
        result.append(({i:int(x*d) for i,x in enumerate(row[:-1]) if x},int(row[-1]*d)))
    return result

def prepare(p,gj):
    n=len(p['cells'])
    dom=[set(range(7)) for _ in range(n)]
    rows=[(dict.fromkeys(range(n),1),sum(map(sum,p['dominoes'])))]
    for clue,ids in p['regions']:
        if clue=='=':
            rows.extend(({ids[0]:1,j:-1},0) for j in ids[1:])
        elif clue!='!=':
            if clue.isdigit():
                lo=hi=int(clue)
                rows.append((dict.fromkeys(ids,1),lo))
            elif clue[0]=='<': lo,hi=0,int(clue[1:])-1
            else: lo,hi=int(clue[1:])+1,6*len(ids)
            for i in ids:
                dom[i].intersection_update(range(max(0,lo-6*(len(ids)-1)),min(6,hi)+1))
    fixed={i:min(d) for i,d in enumerate(dom) if len(d)==1}
    for i,v in fixed.items():
        if ({i:1},v) not in rows: rows.append(({i:1},v))
    meta=dict(initial_fixed=len(fixed),equations=len(rows))
    extra=[]
    if gj:
        start=perf_counter_ns()
        reduced=reduce_rows(rows,n)
        meta.update(rank=len(reduced),free_variables=n-len(reduced),rref_fixed=0)
        for co,b in reduced:
            if len(co)==1:
                i,k=next(iter(co.items()))
                if b%k: dom[i].clear()
                else: dom[i].intersection_update({b//k})
                meta['rref_fixed']+=1
            elif (co,b) not in rows: extra.append((co,b))
        meta.update(additional_fixed=sum(len(d)==1 for d in dom)-len(fixed),
                    gj_ms=(perf_counter_ns()-start)/1e6)
    return dom,rows+extra,meta

def solve(p,gj=False):
    start=perf_counter_ns()
    dom,rows,meta=prepare(p,gj)
    cells=p['cells']
    n=len(cells)
    neighbors=[[j for j,b in enumerate(cells) if adjacent(a,b)] for a in cells]
    remaining=inventory(p)
    options=[(t,a,b) for t in sorted(remaining) for a,b in sorted({t,t[::-1]})]
    board=[None]*n
    path=[]
    nodes=0
    def feasible():
        for clue,ids in p['regions']:
            if clue=='=' or clue.isdigit(): continue
            vals=[board[i] for i in ids if board[i] is not None]
            if clue=='!=':
                if len(set(vals))!=len(vals) or len(ids)>7: return False
            elif clue[0]=='<':
                if sum(vals)+sum(min(dom[i]) for i in ids if board[i] is None)>=int(clue[1:]): return False
            elif sum(vals)+sum(max(dom[i]) for i in ids if board[i] is None)<=int(clue[1:]): return False
        for co,rhs in rows:
            low=high=0
            for i,k in co.items():
                if board[i] is not None:
                    low+=board[i]*k
                    high+=board[i]*k
                else:
                    a,b=k*min(dom[i]),k*max(dom[i])
                    low+=min(a,b)
                    high+=max(a,b)
            if not low<=rhs<=high: return False
        return True

    def search():
        nonlocal nodes
        nodes+=1
        if len(path)==len(p['dominoes']): return path.copy()
        best=None
        for i,v in enumerate(board):
            if v is not None: continue
            choices=[(j,t,a,b) for j in neighbors[i] if board[j] is None
                     for t,a,b in options if remaining[t] and a in dom[i] and b in dom[j]]
            if not choices: return None
            if best is None or len(choices)<len(best):
                cell,best=i,choices
        for j,t,a,b in best:
            board[cell],board[j]=a,b
            if feasible():
                remaining[t]-=1
                path.append((cell,j,a,b))
                found=search()
                if found is not None: return found
                path.pop()
                remaining[t]+=1
            board[cell]=board[j]=None
        return None
    meta['prep_ms']=(perf_counter_ns()-start)/1e6
    result=search() if all(dom) and feasible() else None
    meta.update(nodes=nodes,total_ms=(perf_counter_ns()-start)/1e6)
    return result,meta
