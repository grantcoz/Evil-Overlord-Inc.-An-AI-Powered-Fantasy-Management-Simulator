"""Interpret one natural-language order without mutating game state."""
import json
from ai.llm_provider import generate
from game.part1 import available

def legal_orders(gm):
    return {a:label for a,label,_ in available(gm.state)
            if not gm.state.won and not (a=='scout' and gm.assignment is not None)}

def interpret(gm, text):
    choices=legal_orders(gm)
    if not text.strip() or not choices: return None
    prompt=("Select exactly one available action matching the player's explicit order. "
            "If unavailable, ambiguous, a question, or multiple actions, return none. "
            "Return JSON with reply equal to the exact action ID or none, and emotion neutral. "
            "Available actions: "+json.dumps(choices))
    raw,_=generate([{'role':'system','content':prompt},{'role':'user','content':text[:1000]}],'mordecai')
    action=json.loads(raw).get('reply')
    return action if isinstance(action,str) and action in choices else None

def execute(gm, action):
    if action not in legal_orders(gm): raise ValueError('Action no longer available')
    return gm.act(action)
