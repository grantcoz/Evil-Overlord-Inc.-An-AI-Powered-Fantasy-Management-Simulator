from game.part1 import Part1State, apply, event, plan
from dialogue.hybrid import interpret,respond

def execute(actions):
    s=Part1State()
    for a in actions:
        s=apply(s,a)
        assert s is not None,a
    return s

def test_disguise_route():
    s=execute(['travel:square','travel:downtown','buy_disguise','travel:square','travel:castle_gate','enter','take_crown','escape'])
    assert s.won and s.gold==70

def test_magic_route():
    s=execute(['travel:square','travel:mages','spell','travel:square','travel:castle_gate','enter','take_crown','escape'])
    assert s.won and s.gold==80

def test_tavern_event_unlocks_route():
    s=execute(['travel:square','travel:tavern'])
    s=event(s,'help')
    assert 'contact' in s.flags
    for a in ['travel:square','travel:castle_gate','enter','take_crown','escape']:
        s=apply(s,a)
        assert s is not None
    assert s.won

def test_invalid_actions_do_not_mutate():
    s=Part1State()
    assert apply(s,'take_crown') is None
    assert event(s,'bet') is None
    assert s.gold==100

def test_planners_find_goal():
    for algorithm in ('bfs','ucs','astar'):
        result=plan(Part1State(),algorithm)
        assert result and result['actions']
        s=execute(result['actions'])
        assert s.won

def test_hybrid_intents_are_read_only():
    assert interpret('Can you scout the castle?')=='scout'
    assert respond('veyra',text='Can you scout the castle?')['state_changed'] is False
    assert respond('veyra',selected='scout')['intent']=='scout'

def test_all_search_and_heuristic():
    from game.part1 import heuristic, available
    start=Part1State(); seen=set(); queue=[start]
    while queue:
        s=queue.pop(); key=(s.location,s.gold,s.inventory,s.flags)
        if key in seen: continue
        seen.add(key)
        u=plan(s,'ucs'); a=plan(s,'astar')
        assert (u is None)==(a is None)
        if u: assert heuristic(s)<=u['cost']==a['cost']
        if not s.won:
            queue.extend(apply(s,k) for k,_,_ in available(s))
    assert plan(start,'dfs')

def test_advisors():
    from game.advisors import negotiate,retrieve
    assert negotiate(25,1)['probability']>negotiate(25)['probability']
    assert retrieve('Dark Lord disappeared')[0][0]=='succession'
