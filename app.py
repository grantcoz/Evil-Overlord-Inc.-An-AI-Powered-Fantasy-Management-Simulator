"""Run from repository root: python -m streamlit run app.py"""
import streamlit as st
import os
from ai.orders import interpret, execute, legal_orders
from game.part1 import LOCATIONS, available, apply, event, Part1State, plan
from dialogue.hybrid import TOPICS, respond
from game.advisors import negotiate, retrieve
from ai.vgm import EVENTS
from ai.advanced import AdvancedMaster as GameMaster
from ai.characters import PROFILES, talk
from pathlib import Path

st.set_page_config(page_title='Evil Overlord Inc. — Part I',layout='wide',page_icon='🏰')
st.markdown("\n<style>\n.stApp {background: radial-gradient(ellipse at top, #30203d 0%, #17121e 55%, #100e16 100%); color:#f2e6d5;}\n[data-testid=\"stHeader\"] {background:transparent;}\n[data-testid=\"stSidebar\"] {background:#201729;}\nh1,h2,h3,h4 {color:#e8c58a !important; font-family:Georgia,serif;}\n.stButton > button {background:#39263f;color:#f7e7cf;border:1px solid #9b794c;border-radius:8px;}\n.stButton > button:hover {background:#59406a;color:#fff1cf;border-color:#e8c58a;}\n[data-testid=\"stChatMessage\"] {background:#261c30;border:1px solid #80613f;border-radius:12px;padding:16px;}\n[data-testid=\"stMetric\"] {background:#241b2d;border:1px solid #68523e;border-radius:10px;padding:12px;}\n[data-testid=\"stCaptionContainer\"] {color:#c9b6ce;}\n</style>\n",unsafe_allow_html=True)
if 'gm' not in st.session_state: st.session_state.gm=GameMaster()
gm=st.session_state.gm
if 'talk' not in st.session_state: st.session_state.talk=None
s=gm.state
st.title('🏰 Evil Overlord Inc.')
st.caption('Part I: The Worst Overlord Ever · A Crown for a Clown · presentation demo')
opening=[
    ('Archibald','Ah! You are awake. The succession ritual was a triumph. Except for the part where I summoned the wrong person.'),
    ('Mordecai','Our previous Overlord vanished. Congratulations: you are now in charge. I have prepared several contingency plans, including one for your inevitable confusion.'),
    ('Gribble','Welcome, boss! Disguises, supplies, questionable discounts. All available at perfectly reasonable prices.'),
    ('Veyra','I scout things. Usually eventually. If you want the royal crown, we should probably start with the castle.'),
    ('Mordecai','Your first objective: acquire the royal crown and return to headquarters. Try not to bankrupt us.')
]
if 'opening_step' not in st.session_state: st.session_state.opening_step=0
if st.session_state.opening_step<len(opening):
    speaker,line=opening[st.session_state.opening_step]
    st.subheader('The summoning · Black Dominion HQ')
    portrait=Path('assets/characters')/speaker.lower()/'neutral.png'
    art, dialogue=st.columns([1,2],vertical_alignment='center')
    with art:
        if portrait.exists(): st.image(str(portrait),width=220)
        else: st.markdown('### '+speaker)
    with dialogue:
        st.caption(f'Scene {st.session_state.opening_step+1} of {len(opening)}')
        st.chat_message('assistant').write('**'+speaker+':** '+line)
        if st.button('Continue story'):
            st.session_state.opening_step+=1;st.rerun()
        if st.button('Skip introduction'):
            st.session_state.opening_step=len(opening);st.rerun()
    st.stop()
st.info('Objective: steal the royal crown and return to headquarters.')
if s.won:
    st.markdown('## 👑 A Crown for a Clown — Victory')
    st.success('You returned to Black Dominion HQ with the royal crown. Part I complete!')
    st.write('Mordecai: Against several thousand possible outcomes, you actually succeeded.')
    st.write('Gribble: Excellent! Now, about my commission...')
    if st.button('Start over'):
        st.session_state.clear();st.rerun()
if st.sidebar.button('Reset presentation demo'):
    st.session_state.clear(); st.rerun()
if st.sidebar.button('Save locally'):gm.save('savegame.json')
if Path('savegame.json').exists() and st.sidebar.button('Load local save'):
    st.session_state.gm=GameMaster.load('savegame.json');st.session_state.talk=None;st.rerun()
provider=st.sidebar.selectbox('Dialogue provider',['ollama','offline','openai'])
os.environ['LLM_PROVIDER']=provider
if provider=='ollama':
    os.environ['OLLAMA_MODEL']=st.sidebar.selectbox('Local model',['qwen3:4b','qwen3:8b'])
left,right=st.columns([2,1])
with left:
    st.subheader('📍 '+LOCATIONS[s.location][0]);st.write(LOCATIONS[s.location][1])
    # Existing art is optional; never crash if the prototype lacks an asset.
    if s.location == 'mages':
        try:
            from ui.scenes import render_scene
            st.image(render_scene(),use_container_width=True)
        except (FileNotFoundError,ImportError): pass
    st.markdown('#### Give an order')
    order=st.text_input('Describe one action',placeholder='Travel to Main Square')
    if st.button('Interpret order',disabled=not order.strip() or provider=='offline' or s.won):
        st.session_state.pending_order=None
        try:
            with st.spinner('Interpreting order...'):
                st.session_state.pending_order=interpret(gm,order)
            if not st.session_state.pending_order: st.info('No matching available action. Try a single action from the menu.')
        except Exception as exc: st.warning('Order interpretation failed: '+type(exc).__name__)
    pending=st.session_state.get('pending_order')
    if pending in legal_orders(gm):
        st.info('Proposed action: '+legal_orders(gm)[pending])
        if st.button('Confirm order'):
            st.session_state.pending_order=None
            execute(gm,pending);st.rerun()
        if st.button('Cancel order'):
            st.session_state.pending_order=None;st.rerun()
    st.markdown('#### Explore and act')
    for action,label,_ in available(s):
        if st.button(label+f' ({gm.probability(action):.0%})',key='act_'+action,disabled=s.won or (action=='scout' and gm.assignment is not None)):
            gm.act(action);st.rerun()
    if gm.pending:
        e=next(e for e in EVENTS if e['id']==gm.pending)
        st.warning(e['title'])
        for choice in ('help','exploit','ignore'):
            if st.button(choice.title(),key='event_'+choice):
                gm.encounter(choice);st.rerun()
    with st.expander('VGM inspector'):
        st.write(gm.history[-10:]);st.write('Pending reconnaissance:',gm.assignment)
        st.write(gm.candidates())
    if s.location=='downtown' and 'disguise' not in s.inventory and not s.won:
        bid=st.slider('Negotiate disguise price',15,40,25)
        if st.button('Make offer',disabled=s.gold<bid):gm.bargain(bid);st.rerun()
    st.markdown('#### Talk to characters')
    profiles={**PROFILES,**gm.dynamic_npcs}
    names=[n for n,p in profiles.items() if n in TOPICS or gm.positions.get(n,p['location'])==s.location]
    st.write('**Side quests**')
    for q in gm.quests:
        st.write(q['title'], '—', LOCATIONS[q['destination']][0], '—', q['status'])
        if q['status']=='active' and q['destination']==s.location and not s.won and st.button('Attempt '+q['title'],key=q['id']):gm.quest(q['id']);st.rerun()
    character=st.selectbox('Character',names,format_func=lambda n:profiles[n]['name'])
    if gm.positions.get(character)==s.location and not s.won:
        for kind in ('encourage','criticize','apologize','praise'):
            if st.button(kind.title(),key=kind):gm.relationship(character,kind);st.rerun()
    options=TOPICS.get(character,[])
    selected=st.selectbox('Suggested topic',['Free-form input']+[label for _,label in options])
    custom=st.text_input('Or say anything')
    if st.button('Speak',disabled=selected=='Free-form input' and not custom.strip()):
        text=custom if selected=='Free-form input' else selected
        with st.spinner('Generating dialogue...'):
            st.session_state.talk=(character,gm.speak(character,text))
    with st.expander('Conversation history'):
        for message in gm.memory.get(character,[]):
            st.chat_message(message['role']).write(message['content'])
    if st.session_state.talk and st.session_state.talk[0] in profiles:
        name,reply=st.session_state.talk
        portrait=Path('assets/characters')/name/(reply['emotion']+'.png')
        if not portrait.exists(): portrait=portrait.with_name('neutral.png')
        if portrait.exists(): st.image(str(portrait),width=220)
        st.chat_message('assistant').write('**'+profiles[name]['name']+':** '+reply['reply'])
        st.caption(reply['emotion']+' · '+reply['mode']+(' · '+str(reply['latency_ms'])+' ms' if 'latency_ms' in reply else ''))
        if reply.get('error'): st.warning('Dialogue provider failed: '+reply['error']+'. Check Ollama or API configuration.')
with right:
    st.subheader('📋 Dominion ledger')
    st.write(gm.clock)
    st.metric('Gold',s.gold);st.metric('Suspicion',s.suspicion);st.metric('Turn',s.turn)
    st.write('**Inventory:** '+(', '.join(s.inventory) or 'Empty'))
    st.write('**Known opportunities:** '+(', '.join(sorted(s.flags)) or 'None yet'))
    show_inspector=st.checkbox('Show AI inspector',value=False)
    if show_inspector:
        st.markdown('#### 🧠 Mordecai’s AI Inspector')
        algorithm=st.selectbox('Search algorithm',['bfs','dfs','ucs','astar'],format_func=lambda x:{'bfs':'BFS (fewest actions)','dfs':'DFS (depth first)','ucs':'UCS (lowest cost)','astar':'A* (relaxed distance heuristic)'}[x])
        if st.button('Calculate heist plan'):
            result=plan(s,algorithm)
            if result:
                st.write(' → '.join(result['actions']))
                st.json({'total_cost':result['cost'],'nodes_expanded':result['expanded'],'runtime_ms':round(result['ms'],3),'steps':len(result['actions'])})
            else: st.warning('No plan found from this state.')
        st.caption('A* estimates remaining travel plus minimum entry, theft and escape costs. All results are computed live.')
        if st.button('Compare all four algorithms'):
            rows=[]
            for alg in ('bfs','dfs','ucs','astar'):
                r=plan(s,alg)
                if r: rows.append({'Algorithm':alg.upper(),'Actions':len(r['actions']),'Cost':r['cost'],'Expanded':r['expanded'],'ms':round(r['ms'],3)})
            st.table(rows)
        if st.button('Risk-aware search'):st.write(gm.risk_plan())
        if st.button("Evaluate contingency policies"):st.write(gm.contingency())
        with st.expander("NPC goals and relationships"):st.json(gm.social)
        if st.button('Compare risk-aware plans'):
            st.write(gm.advise())
        with st.expander('Gribble: Bayesian negotiation lab'):
            offer=st.slider('Offer for disguise',15,40,25)
            accepted=st.number_input('Observed acceptances at this tier',0,100,0)
            rejected=st.number_input('Observed rejections at this tier',0,100,0)
            n=negotiate(offer,accepted,rejected)
            st.metric('Posterior acceptance probability',f"{n['probability']:.1%}")
            st.write('Expected profit:',round(n['expected_profit'],2),'gold')
            st.caption('Illustrative prior; lab only, does not change inventory or gold.')
        with st.expander('Archibald: lore retrieval lab'):
            q=st.text_input('Ask about the world','What happened to the Dark Lord?')
            for k,v in retrieve(q): st.write('**'+k+'**: '+v)
            st.caption('Local lexical retrieval, not LLM generation.')
    st.markdown('#### Recent events')
    for item in reversed(s.log[-6:]): st.caption('• '+item)
