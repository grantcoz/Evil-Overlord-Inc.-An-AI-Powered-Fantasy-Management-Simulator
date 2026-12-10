"""Bounded procedural content. No generated text is executable."""
import json
from pathlib import Path
from game.part1 import LOCATIONS, LINKS
ROOT=Path(__file__).resolve().parents[1]
EXTRA={'war_room':('War Room','headquarters'),'quarters':('Living Quarters','headquarters'),'laboratory':('Arcane Laboratory','headquarters'),'guild':('Adventurers Guild','square'),'notice_board':('Public Notice Board','square'),'blacksmith':('Blacksmith','downtown'),'tailor':('Tailor and Disguise Shop','downtown'),'library':('Arcane Library','mages'),'alchemy':('Alchemy Shop','mages'),'thieves':('Thieves Den','underworld'),'smuggler':('Smugglers Passage','underworld'),'gambling':('Gambling Hall','tavern')}
for key,(name,parent) in EXTRA.items():
    LOCATIONS[key]=(name,'A corner of the kingdom with opportunities of its own.')
    LINKS[key]=(parent,); LINKS[parent]=LINKS[parent]+(key,)
NPCS={'scraps':('Scraps','quarters'),'cedric':('Sir Cedric','guild'),'hilda':('Hilda Ironhand','blacksmith'),'stitch':('Madame Stitch','tailor'),'quill':('Professor Quill','library'),'pip':('Pip','alchemy'),'silas':('Silas','smuggler'),'jack':('Lucky Jack','gambling'),'elara':('Elara','castle_gate'),'reginald':('Reginald','notice_board'),'rookie':('Recruit Bones','war_room'),'apprentice':('Apprentice Fizz','laboratory')}
TEMPLATES=[('delivery','Deliver a sealed complaint','gold'),('investigate','Investigate a suspicious rumor','intel'),('mediate','Settle an embarrassing dispute','contact'),('repair','Repair a minor disaster','relief')]
def generate(g):
    if g.state.won or len(g.quests)>=30 or any(q['status']=='active' for q in g.quests):return None
    loc=g.state.location
    destinations=[x for x in LINKS[loc] if x!='treasury']
    if not destinations:return None
    kind,title,effect=g.rng.choice(TEMPLATES); dest=g.rng.choice(destinations)
    i=len(g.quests)+1; npc='visitor_'+str(i)
    name=g.rng.choice(['Puddle','Muffin','Crank','Wobble'])+' '+str(i)
    q={'id':f'quest_{i}','title':title,'kind':kind,'origin':loc,'destination':dest,'effect':effect,'npc':npc,'status':'active','reward':g.rng.randint(5,15)}
    g.dynamic_npcs[npc]={'name':name,'location':dest,'persona':'An eccentric local with a small problem.','fallback':f'Please help: {title.lower()}.'}
    g.quests.append(q);return q
