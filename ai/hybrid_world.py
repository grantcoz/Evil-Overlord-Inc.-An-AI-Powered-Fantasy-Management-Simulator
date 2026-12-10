from dataclasses import replace, asdict
import json, random, math
from pathlib import Path
from ai.vgm import GameMaster, EVENTS
from ai.characters import PROFILES
from ai.world import EXTRA,NPCS,generate
from game.part1 import Part1State,LOCATIONS,LINKS,available,apply
from heapq import heappush,heappop
from itertools import count
for key,(name,loc) in NPCS.items():
    PROFILES[key]={'name':name,'location':loc,'persona':'A distinctive local professional in a dysfunctional fantasy kingdom.','fallback':f'{name}: I have enough problems without another overlord.'}
class HybridMaster(GameMaster):
    def __init__(self,seed=42):
        super().__init__(seed);self.quests=[];self.dynamic_npcs={};self.loyalty={n:50 for n in PROFILES};self.mood={n:'neutral' for n in PROFILES};self.positions={n:p['location'] for n,p in PROFILES.items()};self.last_event_turn=-5
    @property
    def clock(self):return f'Day {1+(8+self.state.turn//2)//24}, {(8+self.state.turn//2)%24:02d}:{30*(self.state.turn%2):02d}'
    def candidates(self):
        loc=self.state.location; parent=EXTRA.get(loc,('',loc))[1]
        return [(e,math.exp((e['weight']+min(20,self.state.suspicion*2)+(15 if self.state.gold<30 and e['effect']=='gold' else 0))/20)) for e in EVENTS if e['location']==parent and e['id'] not in self.seen]
    def tick(self):
        before=self.pending;super().tick()
        if not before and self.pending:
            if self.state.turn-self.last_event_turn<3:self.pending=None
            else:self.last_event_turn=self.state.turn
        hour=(8+self.state.turn//2)%24
        for n,p in PROFILES.items():
            self.positions[n]=p['location'] if 8<=hour<20 or n not in ('veyra','gribble','archibald','mordecai') else ('tavern' if n=='veyra' else 'quarters')
            self.mood[n]='sleepy' if hour<7 else 'tired' if self.fatigue[n]>7 else 'annoyed' if self.trust[n]<35 else 'happy' if self.trust[n]>70 else 'neutral'
        if self.state.turn%4==0 and self.rng.random()<.65:generate(self)
    def encounter(self,engage):
        e=next((e for e,w in self.candidates() if e['id']==self.pending),None)
        if not e:raise ValueError('No eligible encounter')
        if engage is False or engage=='ignore':choice='ignore'
        elif engage is True or engage=='help':choice='help'
        elif engage=='exploit':choice='exploit'
        else:raise ValueError('Invalid choice')
        s=self.state;p=self.probability('event') if choice=='help' else self.probability('event')*.8 if choice=='exploit' else 1
        outcome=self.roll(p) if choice!='ignore' else 'declined';good=outcome in ('success','critical_success','partial_success');gold=s.gold;flags=s.flags;susp=s.suspicion
        if good:
            if choice=='exploit':gold+=8;susp+=2
            elif e['effect']=='gold':gold+=10
            elif e['effect']=='intel':flags=flags|{'scouted'}
            elif e['effect']=='contact':flags=flags|{'contact'}
            else:susp=max(0,susp-2)
            if outcome=='partial_success':susp+=1
        elif choice!='ignore':susp+=1+(outcome=='critical_failure')
        self.seen.add(e['id']);self.pending=None
        return self.commit('event:'+e['id']+':'+choice,p,outcome,replace(s,gold=gold,flags=flags,suspicion=susp,turn=s.turn+1,log=(s.log+(e['title']+': '+choice+' / '+outcome,))[-15:]))
    def quest(self,qid):
        q=next((q for q in self.quests if q['id']==qid and q['status']=='active' and q['destination']==self.state.location),None)
        if not q or self.state.won:raise ValueError('Quest unavailable')
        s=self.state;p=self.probability('event');out=self.roll(p);good=out in ('success','critical_success','partial_success');q['status']='completed' if good else 'failed';flags=s.flags
        if good and q['effect']=='intel':flags=flags|{'scouted'}
        if good and q['effect']=='contact':flags=flags|{'contact'}
        return self.commit(qid,p,out,replace(s,gold=s.gold+(q['reward'] if good else 0),flags=flags,suspicion=max(0,s.suspicion-(2 if good and q['effect']=='relief' else 0)+(0 if good else 1)),turn=s.turn+1,log=(s.log+(q['title']+': '+out,))[-15:]))
    def speak(self,name,text):
        if name in self.dynamic_npcs:
            p=self.dynamic_npcs[name]
            if p['location']!=self.state.location:raise ValueError('NPC absent')
            return {'reply':p['fallback'],'emotion':'neutral','mode':'procedural','sources':[]}
        if name not in PROFILES or (name not in ('mordecai','gribble','archibald','veyra') and self.positions[name]!=self.state.location):raise ValueError('NPC absent')
        r=super().speak(name,text);r['emotion']=self.mood[name] if r['mode']!='LLM' else r['emotion'];return r
    def relationship(self,name,kind):
        if name not in self.positions or self.positions[name]!=self.state.location or self.state.won or kind not in ('encourage','criticize'):raise ValueError('Unavailable interaction')
        delta=4 if kind=='encourage' else -4;self.trust[name]=max(0,min(100,self.trust[name]+delta));self.loyalty[name]=max(0,min(100,self.loyalty[name]+delta));s=self.state
        return self.commit('relationship:'+name,1,'success',replace(s,turn=s.turn+1))
    def save(self,path):
        d=dict(self.__dict__);d['state']=asdict(self.state);d['state']['flags']=sorted(self.state.flags);d['seen']=sorted(self.seen);d['rng']=self.rng.getstate();Path(path).write_text(json.dumps(d))
    @classmethod
    def load(cls,path):
        d=json.loads(Path(path).read_text());g=cls();s=d.pop('state');s.update(flags=frozenset(s['flags']),inventory=tuple(s['inventory']),log=tuple(s['log']));g.state=Part1State(**s)
        def tup(x):return tuple(map(tup,x)) if isinstance(x,list) else x
        g.rng.setstate(tup(d.pop('rng')));d['seen']=set(d['seen']);d['observations']={int(k):tuple(v) for k,v in d['observations'].items()};g.__dict__.update(d);return g
    def risk_plan(self,risk=8):
        # Search successful branches with additive negative log risk; no claim of contingency optimality.
        serial=count();queue=[(0,next(serial),self.state,(),0,1.)];best={};expanded=0
        while queue and expanded<30000:
            score,_,s,steps,cost,p=heappop(queue);key=(s.location,s.gold,s.inventory,s.flags,s.suspicion)
            if score>=best.get(key,float('inf')):continue
            best[key]=score;expanded+=1
            if s.won:return {'actions':steps,'cost':cost,'probability':p,'expanded':expanded,'objective':score}
            for a,_,w in available(s):
                n=apply(s,a);prob=self.probability(a,s);heappush(queue,(score+w-risk*math.log(max(prob,1e-12)),next(serial),n,steps+(a,),cost+w,p*prob))
        return None
