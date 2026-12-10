from ui.presentation import new_game, portrait_path, recommendation
from ai.orders import execute
import pytest

def test_seed_reproducibility():
    a,b=new_game('Presentation'),new_game('Presentation')
    for action in ('travel:square','travel:downtown','buy_disguise'):
        assert a.act(action)==b.act(action)
        assert a.state==b.state
    assert a.history==b.history

def test_recommendation_read_only():
    gm=new_game('Presentation')
    state=gm.state
    assert 'Mordecai' in recommendation(gm)
    assert gm.state==state

def test_invalid_order():
    gm=new_game('Presentation')
    with pytest.raises(ValueError): execute(gm,'give_gold')
    assert gm.state.gold==100

def test_missing_portrait():
    assert portrait_path('nonexistent_character') is None
    assert portrait_path('../bad') is None

def test_demo_heist():
    gm=new_game('Presentation')
    for action in ('travel:square','travel:downtown','buy_disguise','travel:square','travel:castle_gate'):
        gm.act(action)
    for action in ('enter:disguise','take_crown','escape'):
        for _ in range(12):
            gm.act(action)
            if (action=='enter:disguise' and gm.state.location=='treasury') or (action=='take_crown' and 'crown' in gm.state.inventory) or gm.state.won: break
        else: pytest.fail('Demo route failed at '+action)
    assert gm.state.won
