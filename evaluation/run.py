"""Repeated seeded live VGM simulations; deterministic UCS policy replans each turn."""
import csv, time
from pathlib import Path
from ai.advanced import AdvancedMaster
from game.part1 import plan,available

def run(n=30):
    rows=[]
    for alg in ('bfs','ucs','astar'):
        for seed in range(n):
            g=AdvancedMaster(seed);start=time.perf_counter();cost=0;cache={}
            for _ in range(40):
                if g.state.won:break
                s=g.state;k=(s.location,s.gold,s.inventory,s.flags)
                if k not in cache:cache[k]=plan(s,alg)
                r=cache[k]
                if not r or not r['actions']:break
                a=r['actions'][0]
                if a=='scout' and g.assignment is not None:
                    a=next(a for a,_,_ in available(s) if a.startswith('travel:'))
                cost+=next(w for x,_,w in available(s) if x==a);g.act(a)
            rows.append(dict(algorithm=alg,seed=seed,won=int(g.state.won),turns=g.state.turn,cost=cost,ms=round((time.perf_counter()-start)*1000,3)))
    p=Path(__file__).with_name('results.csv')
    with p.open('w') as f:w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    for alg in ('bfs','ucs','astar'):
        r=[x for x in rows if x['algorithm']==alg];print(alg,sum(x['won'] for x in r),len(r),sum(x['turns'] for x in r)/len(r))
if __name__=='__main__':run()
