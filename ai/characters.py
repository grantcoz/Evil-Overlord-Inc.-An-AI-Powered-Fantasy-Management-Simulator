import json, os, re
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
    if not os.getenv('OPENAI_API_KEY'): return result
    try:
        from openai import OpenAI
        client=OpenAI(timeout=12,max_retries=0)
        prompt=f"Roleplay {p['name']}: {p['persona']}. Never claim to change state. Unknown lore stays unknown. Return JSON with reply and emotion from {EMOTIONS}. Context: {state.location}, gold {state.gold}, flags {sorted(state.flags)}. Lore: {lore}."
        r=client.chat.completions.create(model=os.getenv('MODEL_'+name.upper(),os.getenv('OPENAI_MODEL','gpt-4o-mini')),messages=[{'role':'system','content':prompt}]+list(history)[-6:]+[{'role':'user','content':text}],response_format={'type':'json_object'})
        d=json.loads(r.choices[0].message.content)
        if isinstance(d.get('reply'),str): result.update(reply=d['reply'][:1500],emotion=d.get('emotion') if d.get('emotion') in EMOTIONS else 'neutral',mode='LLM')
    except Exception: result['mode']='offline fallback'
    return result
