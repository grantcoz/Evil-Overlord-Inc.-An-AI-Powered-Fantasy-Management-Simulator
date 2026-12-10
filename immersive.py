"""Local single-player frontend; run python immersive.py."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import RLock
import json, os, webbrowser
from urllib.parse import urlsplit
from threading import Timer
from ui.presentation import new_game, portrait_path, recommendation
from ai.characters import PROFILES
from ai.orders import legal_orders, interpret, execute
from dialogue.hybrid import TOPICS
from game.part1 import LOCATIONS, plan
from game.advisors import negotiate, retrieve
from ai.vgm import EVENTS
from ai.world import EXTRA

ROOT=Path(__file__).resolve().parent
lock=RLock()
mode='Presentation'
gm=new_game(mode)
opening=[
('archibald','Ah! You are awake. The succession ritual was a triumph. Except for the part where I summoned the wrong person.'),
('mordecai','Our previous Overlord vanished. Congratulations: you are now in charge.'),
('gribble','Welcome, boss! Disguises, supplies, questionable discounts.'),
('veyra','I scout things. Usually eventually.'),
('mordecai','Acquire the royal crown and return to headquarters. Try not to bankrupt us.')]
step=0
reply=None
pending=None
opening_reaction=None
# Reuse existing artwork for optional locations until dedicated background assets exist.
BACKGROUND_ALIASES={'downtown':'square.jpg','mages':'wizard_tower.png','underworld':'tavern.jpg'}
def background_for(location):
    key=location
    for _ in range(3):
        if key in BACKGROUND_ALIASES:
            candidate=ROOT/'assets'/'backgrounds'/BACKGROUND_ALIASES[key]
        else:
            candidate=ROOT/'assets'/'backgrounds'/(key+'.jpg')
        if candidate.is_file():
            return '/'+candidate.relative_to(ROOT).as_posix()
        if key not in EXTRA:break
        key=EXTRA[key][1]
    return None

def snapshot():
    s=gm.state
    profiles={**PROFILES,**gm.dynamic_npcs}
    names=[n for n,p in profiles.items() if n in TOPICS or gm.positions.get(n,p['location'])==s.location]
    cast=[]
    for n in names:
        p=portrait_path(n,reply[1].get('emotion','neutral') if reply and reply[0]==n else 'neutral')
        cast.append(dict(id=n,name=profiles[n]['name'],portrait='/'+p.relative_to(ROOT).as_posix() if p else None,topics=[label for _,label in TOPICS.get(n,[])],present=gm.positions.get(n)==s.location))
    event_detail=next((e for e in EVENTS if e['id']==gm.pending),None)
    scouting=dict(remaining=max(0,gm.assignment-s.turn) if gm.assignment is not None else None, probability=gm.probability('scout'), completed='scouted' in s.flags, goal=gm.social['veyra']['goal'], last=next((h for h in reversed(gm.history) if h['action']=='npc:scout'),None))
    return dict(event_detail=event_detail,scouting=scouting,latest_decision=gm.history[-1] if gm.history else None,mode=mode,provider=os.getenv('LLM_PROVIDER','ollama'),model=os.getenv('OLLAMA_MODEL','qwen3:4b'),location=LOCATIONS[s.location][0],background=background_for(s.location),gold=s.gold,suspicion=s.suspicion,turn=s.turn,clock=str(gm.clock),won=s.won,cast=cast,opening=opening[step] if step<len(opening) else None,opening_reaction=opening_reaction,reply=reply,orders=[dict(id=a,label=l,p=gm.probability(a)) for a,l in legal_orders(gm).items()],pending=pending,inventory=s.inventory,flags=sorted(s.flags),log=s.log,memory=gm.memory,quests=gm.quests,assignment=gm.assignment,event=next((e['title'] for e in EVENTS if e['id']==gm.pending),None),can_bargain=s.location=='downtown' and 'disguise' not in s.inventory and not s.won)
def command(d):
    global gm,mode,step,reply,pending,opening_reaction
    op=d['op']; result=None
    if op=='new':
        mode=d['mode'] if d['mode'] in ('Normal','Presentation') else 'Presentation'
        gm=new_game(mode);step=0;reply=None;pending=None;opening_reaction=None
    elif op=='next':
        if step<len(opening):step+=1
        opening_reaction=None
    elif op=='skip':step=len(opening);opening_reaction=None
    elif op=='intro_response':
        if step>=len(opening):raise ValueError('Introduction already complete')
        choice=str(d.get('choice',''))
        reactions_by_speaker={
            'archibald': {'ask': "My summoning spell brought you here instead of its intended target. A minor technicality!", 'accept': "Splendid! I shall call this a successful experiment.", 'skeptical': "Ridiculous? Certainly. Impossible? Apparently not."},
            'mordecai': {'ask': "The former Overlord vanished. I have no reliable intelligence on his whereabouts.", 'accept': "Excellent. We can begin planning immediately.", 'skeptical': "Your objection is noted. Unfortunately, our alternatives are worse."},
            'gribble': {'ask': "The old boss disappeared, and business has been terrible ever since.", 'accept': "Wonderful! Shall I open a company account in your name?", 'skeptical': "Ridiculous is our business model, boss."},
            'veyra': {'ask': "Nobody knows where the old boss went. Believe me, I've looked.", 'accept': "Fine by me. Just give me a little notice before the next disaster.", 'skeptical': "Finally, someone around here with common sense."}
        }
        reactions=reactions_by_speaker[opening[step][0]]
        if choice not in reactions:raise ValueError('Unknown introduction response')
        opening_reaction=reactions[choice]
    
    elif op=='speak':
        n=d['character']
        if n not in [c['id'] for c in snapshot()['cast']]:raise ValueError('Character unavailable')
        reply=(n,gm.speak(n,str(d['text'])[:1000]))
    elif op=='act':
        action=str(d.get('action',''))
        execute(gm,action);pending=None;reply=None
    elif op=='interpret':
        try:pending=interpret(gm,str(d['text'])[:1000])
        except Exception as exc:raise ValueError('Unable to interpret order; use the suggested actions or check Ollama.') from exc
    elif op=='confirm':
        if pending is None:raise ValueError('No proposed order')
        execute(gm,pending);pending=None;reply=None
    elif op=='cancel':pending=None
    elif op=='event':
        if not gm.pending or d['choice'] not in ('help','exploit','ignore'):raise ValueError('No valid encounter')
        gm.encounter(d['choice'])
    elif op=='relationship':
        if gm.state.won or gm.positions.get(d['character'])!=gm.state.location:raise ValueError('Character unavailable')
        gm.relationship(d['character'],d['kind'])
    elif op=='bargain':
        bid=int(d['bid'])
        if not snapshot()['can_bargain'] or not 15<=bid<=40 or bid>gm.state.gold:raise ValueError('Invalid offer')
        gm.bargain(bid)
    elif op=='quest':
        if gm.state.won or not any(q['id']==d['id'] and q['status']=='active' and q['destination']==gm.state.location for q in gm.quests):raise ValueError('Quest unavailable')
        gm.quest(d['id'])
    elif op=='save':gm.save(str(ROOT/'savegame.json'))
    elif op=='load':gm=type(gm).load(str(ROOT/'savegame.json'));step=len(opening);reply=None;pending=None;opening_reaction=None
    elif op=='settings':
        if d['provider'] not in ('ollama','offline','openai') or d['model'] not in ('qwen3:4b','qwen3:8b'):raise ValueError('Invalid provider')
        os.environ['LLM_PROVIDER']=d['provider'];os.environ['OLLAMA_MODEL']=d['model']
    elif op=='plan':
        if d['algorithm'] not in ('bfs','dfs','ucs','astar'):raise ValueError('Unknown algorithm')
        result=plan(gm.state,d['algorithm'])
    elif op=='compare':result={a:plan(gm.state,a) for a in ('bfs','dfs','ucs','astar')}
    elif op=='risk':result=gm.risk_plan()
    elif op=='contingency':result=gm.contingency()
    elif op=='advice':result=recommendation(gm)
    elif op=='reasoning':result=dict(history=gm.history[-10:],social=gm.social,candidates=gm.candidates())
    elif op=='negotiate':result=negotiate(int(d['offer']),int(d['accepted']),int(d['rejected']))
    elif op=='lore':result=retrieve(str(d['text'])[:1000])
    else:raise ValueError('Unknown operation')
    return dict(state=snapshot(),result=result)
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw):super().__init__(*a,directory=str(ROOT),**kw)
    def send_json(self,data,status=200):
        b=json.dumps(data,default=str).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b)
    def end_headers(self):
        if self.path in ('/', '/ui/immersive.html'):
            self.send_header('Cache-Control', 'no-store')
        super().end_headers()
    def do_GET(self):
        self.path=urlsplit(self.path).path
        if self.path=='/api/state':
            with lock:self.send_json(snapshot())
        elif self.path=='/':self.path='/ui/immersive.html';super().do_GET()
        elif self.path.startswith('/assets/') or self.path in ('/ui/immersive.html',):super().do_GET()
        else:self.send_error(404)
    def do_POST(self):
        if self.path!='/api/command' or self.headers.get('Origin') not in (None,'http://127.0.0.1:8765'):self.send_error(403);return
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0<size<=16384:raise ValueError('Invalid request size')
            d=json.loads(self.rfile.read(size))
            with lock:self.send_json(command(d))
        except Exception as e:self.send_json({'error':str(e)},400)
if __name__=='__main__':
    if not (ROOT/'ui'/'immersive.html').is_file():
        raise SystemExit('Missing ui/immersive.html; check your Git checkout.')
    with ThreadingHTTPServer(('127.0.0.1',8765),Handler) as server:
        print('Open http://127.0.0.1:8765/', flush=True)
        Timer(0.3, lambda: webbrowser.open('http://127.0.0.1:8765/')).start()
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print('\nServer stopped.')
