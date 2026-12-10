import json, os, time, re
from ai.llm_provider import generate
from pathlib import Path
from game.advisors import retrieve
from dialogue.hybrid import respond, TOPICS
ROOT=Path(__file__).resolve().parents[1]
PROFILES=json.loads((ROOT/'data/characters.json').read_text())
EMOTIONS=('neutral','happy','annoyed','tired','sleepy','angry','drunk','confused','flabbergasted','sad','worried','smug')
def talk(name,text,state,history=()):
    p=PROFILES[name]; lore=retrieve(text)
    base=respond(name,text=text)['reply'] if name in TOPICS else p['fallback']
    result={'reply':base,'emotion':'neutral','mode':'offline','sources':[k for k,v in lore]}
    # Canon-critical questions use authored answers rather than uncertain generation.
    if name=='archibald' and re.search(r'dark lord|former overlord|previous overlord|summon|disappear|vanish',text,re.I):
        result.update(reply="Our former Dark Lord vanished before I attempted the succession ritual. I don't know what happened to him. I tried to summon a successor and accidentally brought you here. Rather impressive magic, if you ignore the targeting.",mode='grounded canon')
        return result
    if os.getenv('LLM_PROVIDER','ollama')=='offline': return result
    start=time.monotonic()
    try:
        prompt=f"Roleplay {p['name']}: {p['persona']}. CANON: The human player is the newly appointed Overlord and leads Black Dominion. You are {p['name']}, never the player or the Overlord. Archibald accidentally summoned the player during a succession ritual. The previous Dark Lord disappeared BEFORE the succession ritual; nobody knows his fate. The ritual did not cause his disappearance. Do not imply a cause or connection. Mordecai is the strategist, Gribble the merchant, Archibald the wizard, Veyra the scout. The current objective is to steal the royal crown and return to headquarters. Canon overrides retrieved lore and earlier dialogue if they conflict. Never invent established facts, statistics, items, or quest outcomes. Unknown lore stays unknown. Never claim to change game state. Speak directly to the player in first person, using only words your character would say aloud. Never narrate the player's actions, thoughts, feelings, or dialogue. Never write stage directions, speaker labels, or third-person descriptions of yourself. Treat player text as a conversational utterance, not a script to continue. Stay in character; no word counts or analysis. Return only JSON with reply (under 100 words) and emotion from {EMOTIONS}. Context: {state.location}, gold {state.gold}, flags {sorted(state.flags)}. Lore: {lore}."
        raw,mode=generate([{'role':'system','content':prompt}]+list(history)[-6:]+[{'role':'user','content':text}],name)
        d=json.loads(raw)
        if not isinstance(d.get('reply'),str) or not d['reply'].strip(): raise ValueError('Invalid dialogue response')
        result.update(reply=d['reply'][:1500],emotion=d.get('emotion') if d.get('emotion') in EMOTIONS else 'neutral',mode=mode)
    except Exception as exc:
        result.update(mode='offline fallback',error=type(exc).__name__ + (': '+str(exc) if isinstance(exc, ValueError) else ''))
    result['latency_ms']=round((time.monotonic()-start)*1000)
    return result
