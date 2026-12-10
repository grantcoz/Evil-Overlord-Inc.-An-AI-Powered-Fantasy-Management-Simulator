"""Standalone Part I vertical slice. Rules are deterministic and testable."""
from dataclasses import dataclass, replace
from collections import deque
from heapq import heappush, heappop
from itertools import count
import time

LOCATIONS = {
    'headquarters': ('Black Dominion HQ', 'The paperwork is more frightening than the dungeon.'),
    'square': ('Main Square', 'A statue of the king has been fined for loitering.'),
    'downtown': ('Downtown', 'Merchants sell everything except reasonable warranties.'),
    'mages': ("Mages’ Quarter", 'The local fire code is more of a suggestion.'),
    'underworld': ('Criminal Hub', 'A place where even the shadows have aliases.'),
    'tavern': ('The Crooked Tankard', 'Everyone knows a secret. Nobody remembers whose.'),
    'castle_gate': ('Castle Gate', 'Royal security is impressive from a distance.'),
    'treasury': ('Royal Treasury', 'The crown is surprisingly unguarded once you get inside.'),
}
LINKS = {
    'headquarters': ('square',),
    'square': ('headquarters','downtown','mages','underworld','tavern','castle_gate'),
    'downtown': ('square',), 'mages': ('square',), 'underworld': ('square',),
    'tavern': ('square',), 'castle_gate': ('square','treasury'),
    'treasury': ('castle_gate',),
}

@dataclass(frozen=True)
class Part1State:
    location: str = 'headquarters'
    gold: int = 100
    inventory: tuple[str,...] = ()
    flags: frozenset[str] = frozenset()
    suspicion: int = 0
    turn: int = 0
    log: tuple[str,...] = ()

    @property
    def won(self):
        return 'crown' in self.inventory and self.location == 'headquarters'


def available(state):
    result = [('travel:'+dest, 'Travel to '+LOCATIONS[dest][0], 1) for dest in LINKS[state.location] if dest != 'treasury']
    loc, f, inv = state.location, state.flags, state.inventory
    if loc == 'downtown' and 'disguise' not in inv and state.gold >= 30:
        result.append(('buy_disguise','Buy a dubious royal disguise (30 gold)',2))
    if loc == 'underworld' and 'bribed' not in f and state.gold >= 45:
        result.append(('bribe','Bribe a castle contact (45 gold)',2))
    if loc == 'mages' and 'spell' not in f and state.gold >= 20:
        result.append(('spell','Commission a magical bypass (20 gold)',2))
    if loc == 'tavern' and 'brawl_resolved' not in f:
        result.append(('help_guard','Help a guard in a tavern brawl',2))
    if loc == 'square' and 'scouted' not in f:
        result.append(('scout','Ask Veyra to scout the castle',2))
    if loc == 'castle_gate':
        for route, condition, weight in [('stealth','scouted' in f,4),('disguise','disguise' in inv,3),('bribe','bribed' in f,2),('magic','spell' in f,2),('contact','contact' in f,1)]:
            if condition: result.append(('enter:'+route,'Enter using '+route,weight))
        if any(x in f for x in ('bribed','spell','contact','scouted')) or 'disguise' in inv:
            result.append(('enter','Infiltrate the castle (improvise)',5))
    if loc == 'treasury' and 'crown' not in inv:
        result.append(('take_crown','Take the crown',2))
    if loc == 'treasury' and 'crown' in inv:
        result.append(('escape','Escape to headquarters',3))
    return result


def apply(state, action):
    legal = {key for key,_,_ in available(state)}
    if action not in legal:
        return None
    location, gold, inv, flags, suspicion = state.location,state.gold,state.inventory,set(state.flags),state.suspicion
    if action.startswith('travel:'):
        location = action.split(':',1)[1]
        message = 'Traveled to '+LOCATIONS[location][0]+'.'
    elif action == 'buy_disguise':
        gold -= 30; inv += ('disguise',); message = 'Purchased a disguise. It smells faintly of cabbage.'
    elif action == 'bribe':
        gold -= 45; flags.add('bribed'); message = 'A castle contact agrees to look the other way.'
    elif action == 'spell':
        gold -= 20; flags.add('spell'); message = 'Archibald prepared a bypass spell. Probably.'
    elif action == 'help_guard':
        flags.update(('contact','brawl_resolved')); message = 'A grateful guard offers a way into the castle.'
    elif action == 'scout':
        flags.add('scouted'); message = 'Veyra finally reports a poorly watched service entrance.'
    elif action == 'enter' or action.startswith('enter:'):
        route=action.partition(':')[2] or 'improvise'; location='treasury'; suspicion += {'stealth':0,'disguise':1,'bribe':1,'magic':3,'contact':0,'improvise':2}[route]; message='You reach the treasury using '+route+'.'
    elif action == 'take_crown':
        inv += ('crown',); suspicion += 2; message = 'You have the crown! The kingdom will want a receipt.'
    else:
        location = 'headquarters'; message = 'You escape with the crown. Part I complete!'
    return replace(state,location=location,gold=gold,inventory=inv,flags=frozenset(flags),suspicion=suspicion,turn=state.turn+1,log=(state.log+(message,))[-15:])


def plan(start, algorithm='bfs'):
    """Search current state to crown-at-HQ goal; costs are action weights.

    BFS minimizes steps, UCS and A* minimize defined action costs.
    A* uses a relaxed lower bound on remaining action cost.
    """
    if algorithm not in ('bfs','dfs','ucs','astar'): raise ValueError(algorithm)
    began = time.perf_counter()
    serial = count()
    frontier = deque([(start,(),0)]) if algorithm in ('bfs','dfs') else [(0,next(serial),start,(),0)]
    seen = set() if algorithm in ('bfs','dfs') else {}
    def key(state):
        # Turn, narrative log and suspicion do not affect legal actions.
        return (state.location, state.gold, state.inventory, state.flags)
    expanded = 0
    while frontier:
        if algorithm in ('bfs','dfs'):
            state,steps,cost = frontier.pop() if algorithm == 'dfs' else frontier.popleft()
            if key(state) in seen: continue
            seen.add(key(state))
        else:
            _,_,state,steps,cost = heappop(frontier)
            if cost > seen.get(key(state),float('inf')): continue
        expanded += 1
        if state.won:
            return {'actions':steps,'cost':cost,'expanded':expanded,'ms':(time.perf_counter()-began)*1000,'algorithm':algorithm}
        for action,_,weight in available(state):
            nxt = apply(state,action)
            if algorithm in ('bfs','dfs'):
                if key(nxt) not in seen: frontier.append((nxt,steps+(action,),cost+weight))
            elif cost+weight < seen.get(key(nxt),float('inf')):
                seen[key(nxt)] = cost+weight
                heappush(frontier,(cost+weight+(heuristic(nxt) if algorithm=='astar' else 0),next(serial),nxt,steps+(action,),cost+weight))
    return None


def event(state, choice):
    """A reproducible tavern encounter. Player must be at the tavern."""
    if state.location != 'tavern' or 'brawl_resolved' in state.flags:
        return None
    if choice not in ('help','bet','leave'): return None
    flags=set(state.flags); flags.add('brawl_resolved'); gold=state.gold; suspicion=state.suspicion
    if choice=='help': flags.add('contact'); msg='You separate the fighters. A guard owes you a favor.'
    elif choice=='bet': gold+=10; suspicion+=1; msg='You win ten gold betting on the shortest brawler.'
    else: msg='You leave the fight to the professionals. There are none.'
    return replace(state,flags=frozenset(flags),gold=gold,suspicion=suspicion,turn=state.turn+1,log=(state.log+(msg,))[-15:])


def heuristic(s):
    if s.won: return 0
    if 'crown' in s.inventory: return 3 if s.location=='treasury' else 0
    if s.location=='treasury': return 5
    queue=deque([(s.location,0)]); seen={s.location}; distance=0
    while queue:
        node,distance=queue.popleft()
        if node=='castle_gate':break
        for dest in LINKS[node]:
            if dest not in seen:seen.add(dest);queue.append((dest,distance+1))
    return distance+6
