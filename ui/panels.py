"""Gameplay panels; engine remains authoritative."""
import streamlit as st
from game.part1 import LOCATIONS, available
from dialogue.hybrid import TOPICS
from ai.characters import PROFILES
from ai.vgm import EVENTS
from ai.orders import interpret, execute, legal_orders
from ui.presentation import portrait_path, recommendation
from ui.inspector import render_inspector

def scene(gm, provider):
    s=gm.state
    profiles={**PROFILES,**gm.dynamic_npcs}
    names=[n for n,p in profiles.items() if n in TOPICS or gm.positions.get(n,p['location'])==s.location]
    character=st.selectbox('Character',names,format_func=lambda n:profiles[n]['name'])
    if gm.positions.get(character)==s.location and not s.won:
        for col,kind in zip(st.columns(4),('encourage','criticize','apologize','praise')):
            if col.button(kind.title(),key=kind):gm.relationship(character,kind);st.rerun()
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
    if st.session_state.talk and st.session_state.talk[0]==character:
        name,reply=st.session_state.talk
        portrait=portrait_path(name,reply['emotion'])
        art, speech=st.columns([1,3])
        if portrait is not None: art.image(str(portrait),width=180)
        with speech:
            st.markdown('**'+profiles[name]['name']+'**')
            st.write(reply['reply'])
        st.caption(reply['emotion']+' · '+reply['mode']+(' · '+str(reply['latency_ms'])+' ms' if 'latency_ms' in reply else ''))
        if reply.get('error'): st.warning('Dialogue provider failed: '+reply['error']+'. Check Ollama or API configuration.')

def exploration(gm, provider):
    s=gm.state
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
    if s.location=='downtown' and 'disguise' not in s.inventory and not s.won:
        bid=st.slider('Negotiate disguise price',15,40,25)
        if st.button('Make offer',disabled=s.gold<bid):gm.bargain(bid);st.rerun()

def advisors(gm, mode):
    s=gm.state
    with st.expander('Mordecai’s strategic advice',expanded=mode=='Presentation'):
        if st.button('Recommend next move',disabled=s.won):
            st.write(recommendation(gm))

    st.write('Pending reconnaissance:',gm.assignment)

def journal(gm):
    s=gm.state
    st.write('**Inventory:** '+(', '.join(s.inventory) or 'Empty'))
    st.write('**Known opportunities:** '+(', '.join(sorted(s.flags)) or 'None yet'))
    st.write('**Side quests**')
    for q in gm.quests:
        st.write(q['title'], '—', LOCATIONS[q['destination']][0], '—', q['status'])
        if q['status']=='active' and q['destination']==s.location and not s.won and st.button('Attempt '+q['title'],key=q['id']):gm.quest(q['id']);st.rerun()
    st.markdown('#### Recent events')
    for item in reversed(s.log[-12:]): st.caption('• '+item)

def lab(gm):
    with st.expander('VGM inspector'):
        st.write(gm.history[-10:]);st.write('Pending reconnaissance:',gm.assignment)
        st.write(gm.candidates())
    render_inspector(gm)
