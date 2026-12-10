from ai.hybrid_world import HybridMaster
from ai.world import generate
from game.part1 import LOCATIONS,plan
from dataclasses import replace
import pytest

def test_world():
 g=HybridMaster();assert len(LOCATIONS)==20;g.act('travel:war_room');assert g.state.location=='war_room';assert plan(g.state,'astar')
def test_quest():
 g=HybridMaster();q=generate(g);assert q['npc'] in g.dynamic_npcs
 with pytest.raises(ValueError):g.quest(q['id'])
 g.act('travel:'+q['destination']);g.quest(q['id']);assert q['status'] in ('completed','failed')
 with pytest.raises(ValueError):g.quest(q['id'])
def test_save(tmp_path):
 g=HybridMaster();generate(g);g.act('travel:square');p=tmp_path/'save.json';g.save(p);h=HybridMaster.load(p);assert g.state==h.state and g.quests==h.quests and g.rng.random()==h.rng.random()
def test_risk():
 g=HybridMaster();r=g.risk_plan();assert r and 0<r['probability']<=1
