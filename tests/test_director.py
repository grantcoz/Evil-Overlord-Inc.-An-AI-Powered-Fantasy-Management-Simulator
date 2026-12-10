from dataclasses import replace
from game.part1 import Part1State
from ai.director import candidates,resolve
from ai.characters import talk

def test_brawl():
 s=replace(Part1State(),location='tavern'); assert candidates(s)[0][0]=='brawl'; t=resolve(s,'brawl','help'); assert 'contact' in t.flags; assert not candidates(t)
def test_invalid(): assert resolve(Part1State(),'brawl','help') is None
def test_offline(monkeypatch):
 monkeypatch.delenv('OPENAI_API_KEY',raising=False); assert talk('archibald','magic',Part1State())['mode']=='offline'
