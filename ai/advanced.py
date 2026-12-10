"""Extended VGM: bounded social simulation and adaptive rollout planning."""
from dataclasses import replace
from collections import Counter
import math, random
from ai.hybrid_world import HybridMaster
from ai.characters import PROFILES, talk
from game.part1 import available, apply, plan
GOOD={'success','partial_success','critical_success'}
class AdvancedMaster(HybridMaster):
    def __init__(self,seed=42):
        super().__init__(seed)
        self.social={n:dict(respect=50,resentment=0,stress=0,energy=80,goal='work',interactions=[]) for n in PROFILES}
    def relationship(self,name,kind):
        if kind not in ('encourage','criticize','apologize','praise'):raise ValueError('Unknown interaction')
        out=super().relationship(name,'criticize' if kind=='criticize' else 'encourage')
        r=self.social[name]; d=-1 if kind=='criticize' else 1
        r['respect']=max(0,min(100,r['respect']+3*d));r['resentment']=max(0,min(100,r['resentment']-5*d));r['stress']=max(0,min(100,r['stress']-4*d));r['interactions']=(r['interactions']+[kind])[-20:]
        return out
    def tick(self):
        super().tick()
        hour=(8+self.state.turn//2)%24
        for n,r in self.social.items():
            scores={'work':55 if 8<=hour<20 else 10,'rest':100-r['energy'],'socialize':25+r['stress']/2}
            if n=='veyra' and self.assignment is not None:scores['scout']=65+self.trust[n]/4
            goal=max(scores,key=scores.get);r['goal']=goal
            r['energy']=max(0,min(100,r['energy']+(8 if goal=='rest' else -2)))
            r['stress']=max(0,r['stress']-1)
            if goal=='rest' and n in ('veyra','gribble','archibald','mordecai'):self.positions[n]='quarters'
            elif goal=='socialize' and n in ('veyra','gribble','archibald','mordecai'):self.positions[n]='tavern'
            elif goal=='scout':self.positions[n]='castle_gate'
            if r['resentment']>30:self.mood[n]='angry'
            elif r['energy']<25:self.mood[n]='tired'
            elif r['stress']>40:self.mood[n]='worried'
    def probability(self,action,state=None):
        p=super().probability(action,state)
        n={'scout':'veyra','spell':'archibald','bribe':'gribble'}.get(action)
        if n and p<1:
            r=self.social[n];z=math.log(p/(1-p))+(r['respect']-50)*.01-r['stress']*.01-r['resentment']*.008+(r['energy']-80)*.01
            return 1/(1+math.exp(-z))
        return p
    def contingency(self, horizon=16, trials=24, seed=7):
        """Monte Carlo evaluation of first actions followed by adaptive UCS replanning.
        Abstract model excludes autonomous events and delayed scouting; no live mutation.
        """
        rng=random.Random(seed);rows=[];cache={}
        def policy(s):
            key=(s.location,s.gold,s.inventory,s.flags)
            if key not in cache:cache[key]=plan(s,'ucs')
            r=cache[key];return r['actions'][0] if r and r['actions'] else None
        for first,_,_ in available(self.state):
            wins=0;steps=0;branches=Counter()
            for _ in range(trials):
                s=self.state;a=first
                for t in range(horizon):
                    if not a or s.won:break
                    p=self.probability(a,s);r=rng.random();cum=0
                    for out,w in self.distribution(p):
                        cum+=w
                        if r<cum:break
                    n=apply(s,a)
                    if out not in GOOD:n=replace(s,suspicion=s.suspicion+1+(out=='critical_failure'),turn=s.turn+1)
                    elif out=='partial_success':n=replace(n,suspicion=n.suspicion+1)
                    elif out=='critical_success':n=replace(n,suspicion=max(0,n.suspicion-1))
                    s=n;steps+=1;a=policy(s) if not s.won else None
                    if t==0:branches[(out,a or 'stop')]+=1
                wins+=s.won
            rows.append(dict(action=first,completion=wins/trials,mean_steps=steps/trials,branches=[dict(outcome=o,next_action=a,count=c) for (o,a),c in branches.items()]))
        return sorted(rows,key=lambda x:(-x['completion'],x['mean_steps']))
