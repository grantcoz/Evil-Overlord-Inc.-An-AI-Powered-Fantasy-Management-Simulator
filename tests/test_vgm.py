from ai.vgm import GameMaster, EVENTS
from dataclasses import replace
import pytest

def test_controller():
 g=GameMaster();g.act('travel:square');assert g.state.location=='square';g.act('scout');g.act('travel:headquarters');g.act('travel:square');assert g.assignment is None
 with pytest.raises(ValueError):g.act('take_crown')
def test_distribution():
 g=GameMaster();assert len(EVENTS)==42
 for p in (0,.2,.8,1):assert sum(w for _,w in g.distribution(p))==pytest.approx(1)
def test_bargain():
 g=GameMaster();g.state=replace(g.state,location='downtown');g.bargain(30);assert g.history[-1]['action']=='bargain';assert sum(g.observations[2])==1
def test_event():
 g=GameMaster();g.pending='headquarters_0';g.encounter(True);assert 'headquarters_0' in g.seen
