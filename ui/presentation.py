"""Reusable presentation/session helpers, independent of Streamlit."""
from pathlib import Path
from secrets import randbits
from ai.advanced import AdvancedMaster
from game.part1 import plan
from ai.orders import legal_orders

ROOT=Path(__file__).resolve().parents[1]
DEMO_SEED=42

def new_game(mode):
    return AdvancedMaster(DEMO_SEED if mode=='Presentation' else randbits(64))

def portrait_path(name, emotion='neutral'):
    if not name.isidentifier(): return None
    folder=ROOT/'assets'/'characters'/name
    for expression in (emotion,'neutral'):
        if expression.isidentifier():
            path=folder/(expression+'.png')
            if path.is_file(): return path
    return None

def recommendation(gm):
    result=plan(gm.state,'astar')
    if not result or not result['actions']: return 'Mordecai: No further mission actions are required or available.'
    action=result['actions'][0]
    label=legal_orders(gm).get(action)
    if label is None: return 'Mordecai: Wait for the current assignment or choose another available action.'
    return 'Mordecai: I recommend '+label+'. The plan assumes successful actions; we can replan after setbacks.'
