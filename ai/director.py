"""Deterministic utility director; only validated engine actions change state."""
from dataclasses import replace
from game.part1 import event, apply

def candidates(s):
    out=[]
    if s.won: return out
    if s.location=='tavern' and 'brawl_resolved' not in s.flags: out.append(('brawl',55+min(20,s.suspicion*3)))
    if s.location in ('square','downtown') and 'rumor_seen' not in s.flags: out.append(('rumor',25+min(30,s.suspicion*5)))
    if s.location in ('headquarters','square') and 'scouted' not in s.flags and 'delay_seen' not in s.flags: out.append(('delay',30+min(30,s.turn*2)))
    if s.location=='mages' and 'accident_seen' not in s.flags: out.append(('accident',35))
    return sorted(out,key=lambda x:(-x[1],x[0]))
EVENTS={'brawl':('A guard is caught in a tavern brawl.',{'help':'Help the guard','bet':'Bet on the fight','leave':'Leave'}),'rumor':('A courier whispers about increased royal patrols.',{'listen':'Listen','leave':'Ignore'}),'delay':('Veyra has misplaced her reconnaissance schedule.',{'remind':'Remind her','leave':'Let it go'}),'accident':('Archibald has animated a chair. It demands a salary.',{'help':'Help contain it','leave':'Leave'})}
def resolve(s, eid, choice):
    if eid not in dict(candidates(s)) or choice not in EVENTS[eid][1]: return None
    if eid=='brawl': return event(s,choice)
    flag={'rumor':'rumor_seen','delay':'delay_seen','accident':'accident_seen'}[eid]
    msg={'rumor':'The courier leaves.','delay':'Veyra promises to find her schedule.','accident':'The chair resigns.'}[eid]
    return replace(s,flags=s.flags|{flag},turn=s.turn+1,log=(s.log+(msg,))[-15:])
