"""Authoritative session controller; all live mechanical actions pass here."""
from dataclasses import replace
from pathlib import Path
import json, math, random
from game.part1 import Part1State, available, apply, plan
from game.advisors import negotiate, retrieve
from ai.characters import talk, PROFILES
ROOT=Path(__file__).resolve().parents[1]
EVENTS=json.loads((ROOT/'data/events.json').read_text())
class GameMaster:
    def __init__(self, seed=42):
        self.state=Part1State(); self.rng=random.Random(seed); self.pending=None
        self.history=[]; self.memory={}; self.observations={}; self.seen=set()
        self.trust={n:50 for n in PROFILES}; self.fatigue={n:0 for n in PROFILES}
        self.assignment=None
    def probability(self, action, state=None):
        s=state or self.state
        if action.startswith('travel:') or action=='buy_disguise': return 1.0
        base={'scout':.78,'spell':.82,'bribe':.8,'help_guard':.75,'take_crown':.92,'escape':.9,'enter':.55,'enter:stealth':.84,'enter:disguise':.8,'enter:bribe':.9,'enter:magic':.72,'enter:contact':.92}.get(action,.7)
        z=math.log(base/(1-base))-.08*s.suspicion
        if action=='scout': z+=(self.trust['veyra']-50)*.02-self.fatigue['veyra']*.025
        if action=='spell': z-=self.fatigue['archibald']*.025
        return 1/(1+math.exp(-max(-30,min(30,z))))
    def distribution(self,p):
        return [('critical_success',p*.1),('success',p*.7),('partial_success',p*.2),('failure',(1-p)*.85),('critical_failure',(1-p)*.15)] if p<1 else [('success',1)]
    def roll(self,p):
        r=self.rng.random(); total=0
        for name,w in self.distribution(p):
            total+=w
            if r<total:return name
        return 'critical_failure'
    def tick(self):
        if self.assignment is not None and self.state.turn>=self.assignment:
            self.assignment=None
            p=self.probability('scout'); outcome=self.roll(p)
            if outcome in ('success','critical_success','partial_success'):
                self.state=replace(self.state,flags=self.state.flags|{'scouted'},log=(self.state.log+('Veyra returned with reconnaissance.',))[-15:])
            else:self.state=replace(self.state,log=(self.state.log+('Veyra postponed reconnaissance again.',))[-15:])
            self.history.append({'action':'npc:scout','p':p,'outcome':outcome})
        for n in self.fatigue:self.fatigue[n]=max(0,self.fatigue[n]-1)
        if not self.pending and not self.state.won and self.rng.random()<.35:
            candidates=self.candidates()
            if candidates:self.pending=self.rng.choices([e['id'] for e,w in candidates],weights=[w for e,w in candidates])[0]
    def candidates(self):
        s=self.state
        return [(e,math.exp((e['weight']+min(20,s.suspicion*2)+(15 if s.gold<30 and e['effect']=='gold' else 0))/20)) for e in EVENTS if e['location']==s.location and e['id'] not in self.seen]
    def commit(self,action,p,outcome,nxt):
        self.state=nxt; self.history.append({'action':action,'p':p,'outcome':outcome}); self.tick(); return outcome
    def act(self,action):
        s=self.state
        if s.won or action not in {a for a,_,_ in available(s)}:raise ValueError('Illegal action')
        if action=='scout':
            if self.assignment is not None:raise ValueError('Assignment already pending')
            self.assignment=s.turn+3; self.fatigue['veyra']+=10
            return self.commit(action,1,'assigned',replace(s,turn=s.turn+1,log=(s.log+('Veyra accepted the assignment. Eventually.',))[-15:]))
        p=self.probability(action); outcome=self.roll(p); nxt=apply(s,action)
        if outcome in ('failure','critical_failure'):
            nxt=replace(s,turn=s.turn+1,suspicion=s.suspicion+(2 if outcome=='critical_failure' else 1),log=(s.log+(f'{action}: {outcome}. Try another approach.',))[-15:])
        elif outcome=='partial_success':nxt=replace(nxt,suspicion=nxt.suspicion+1)
        elif outcome=='critical_success':nxt=replace(nxt,suspicion=max(0,nxt.suspicion-1))
        if action.startswith('travel:') or nxt.location!=s.location:self.pending=None
        return self.commit(action,p,outcome,nxt)
    def encounter(self,engage):
        e=next((e for e in EVENTS if e['id']==self.pending and e['location']==self.state.location),None)
        if not e:raise ValueError('No eligible encounter')
        s=self.state; p=self.probability('event'); outcome=self.roll(p) if engage else 'declined'; self.seen.add(e['id']); self.pending=None
        gold=s.gold; suspicion=s.suspicion; flags=s.flags
        if outcome in ('success','critical_success','partial_success'):
            if e['effect']=='gold':gold+=10
            elif e['effect']=='contact':flags=flags|{'contact'}
            elif e['effect']=='intel':flags=flags|{'scouted'}
            else:suspicion=max(0,suspicion-2)
            if outcome=='partial_success':suspicion+=1
        elif engage:suspicion+=2 if outcome=='critical_failure' else 1
        return self.commit('event:'+e['id'],p if engage else 1,outcome,replace(s,gold=gold,suspicion=suspicion,flags=flags,turn=s.turn+1,log=(s.log+(e['title']+': '+outcome,))[-15:]))
    def bargain(self,offer):
        s=self.state
        if s.won or s.location!='downtown' or 'disguise' in s.inventory or not 15<=offer<=40 or s.gold<offer:raise ValueError('Illegal offer')
        tier=0 if offer<25 else 1 if offer<30 else 2
        a,b=self.observations.get(tier,(0,0)); p=negotiate(offer,a,b)['probability']; accepted=self.rng.random()<p
        self.observations[tier]=(a+int(accepted),b+int(not accepted))
        return self.commit('bargain',p,'success' if accepted else 'failure',replace(s,gold=s.gold-offer if accepted else s.gold,inventory=s.inventory+('disguise',) if accepted else s.inventory,turn=s.turn+1,log=(s.log+('Gribble '+('accepted.' if accepted else 'rejected the offer.'),))[-15:]))
    def advise(self):
        # Compare deterministic plans by conditional success and cost, not a full stochastic policy.
        options=[]
        for alg in ('bfs','dfs','ucs','astar'):
            r=plan(self.state,alg)
            if not r:continue
            s=self.state; p=1
            for a in r['actions']:p*=self.probability(a,s);s=apply(s,a)
            options.append(dict(r,probability=p,utility=100*p-r['cost']))
        return sorted(options,key=lambda r:-r['utility'])
    def speak(self,name,text):
        if name not in PROFILES:raise ValueError('Unknown character')
        h=self.memory.setdefault(name,[]); result=talk(name,text,self.state,h)
        h.extend([{'role':'user','content':text[:1000]},{'role':'assistant','content':result['reply']}]); self.memory[name]=h[-12:]
        return result
