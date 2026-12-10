from ai.advanced import AdvancedMaster
from dataclasses import replace

def test_social_and_save(tmp_path):
    g=AdvancedMaster();g.relationship('mordecai','criticize');assert g.social['mordecai']['resentment']==5
    p=tmp_path/'save.json';g.save(p);h=AdvancedMaster.load(p);assert h.social==g.social

def test_contingency_readonly():
    g=AdvancedMaster();g.state=replace(g.state,location='treasury',inventory=('crown',));s=g.state;r=g.rng.getstate();rows=g.contingency(trials=4,horizon=4);assert rows and g.state==s and g.rng.getstate()==r
