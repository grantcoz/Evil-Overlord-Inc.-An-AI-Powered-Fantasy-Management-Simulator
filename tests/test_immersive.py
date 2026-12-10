"""Smoke tests for the immersive HTTP presentation adapter (no browser needed)."""
import immersive
from ui.presentation import new_game

def reset():
    immersive.gm=new_game('Presentation')
    immersive.mode='Presentation'
    immersive.step=0
    immersive.reply=None
    immersive.pending=None
    immersive.opening_reaction=None

def test_intro_choices_and_opening():
    reset()
    s=immersive.snapshot()
    assert s['opening'][0]=='archibald'
    assert s['opening_reaction'] is None
    s=immersive.command({'op':'intro_response','choice':'ask'})['state']
    assert 'summoning' in s['opening_reaction']
    s=immersive.command({'op':'next'})['state']
    assert s['opening'][0]=='mordecai'
    assert s['opening_reaction'] is None
    s=immersive.command({'op':'skip'})['state']
    assert s['opening'] is None

def test_all_essential_artwork():
    reset()
    from pathlib import Path
    from ui.presentation import portrait_path
    for character in ('mordecai','archibald','gribble','veyra'):
        assert portrait_path(character) is not None
    for location in ('headquarters','square','tavern','castle_gate','treasury'):
        assert (Path(__file__).resolve().parents[1]/'assets'/'backgrounds'/(location+'.jpg')).exists()

def test_immersive_actions_and_planning():
    reset()
    immersive.command({'op':'skip'})
    plan=immersive.command({'op':'plan','algorithm':'astar'})['result']
    assert plan and 'take_crown' in plan['actions']
    before=immersive.gm.state
    assert immersive.command({'op':'advice'})['state']['gold']==before.gold
    immersive.command({'op':'act','action':'travel:square'})
    assert immersive.gm.state.location=='square'

def test_provider_selection_and_offline_fallback(monkeypatch):
    reset()
    monkeypatch.setenv('LLM_PROVIDER','offline')
    monkeypatch.setenv('OLLAMA_MODEL','qwen3:4b')
    immersive.command({'op':'skip'})
    res=immersive.command({'op':'speak','character':'archibald','text':'Who is in charge?'})
    assert res['state']['reply'][1]['mode']=='offline'
    res=immersive.command({'op':'settings','provider':'offline','model':'qwen3:8b'})
    assert res['state']['model']=='qwen3:8b'

def test_invalid_confirmation():
    reset()
    immersive.command({'op':'skip'})
    from pytest import raises
    with raises(ValueError):
        immersive.command({'op':'confirm'})
