"""Run from repository root: python -m streamlit run app.py"""
import streamlit as st
import os
from ui.stage import render_stage, show_dialogue_stage
from ui.inspector import render_inspector
from ui.presentation import new_game, portrait_path, recommendation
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
mode=st.sidebar.radio('Game mode',['Presentation','Normal'])
if 'gm' not in st.session_state or st.session_state.get('game_mode')!=mode:
    st.session_state.gm=new_game(mode)
    st.session_state.game_mode=mode
    st.session_state.opening_step=0
    st.session_state.talk=None
    st.session_state.pending_order=None
if st.sidebar.button('New game'):
    st.session_state.gm=new_game(mode)
    st.session_state.opening_step=0
    st.session_state.talk=None
    st.session_state.pending_order=None
    st.rerun()
gm=st.session_state.gm
if 'talk' not in st.session_state: st.session_state.talk=None
s=gm.state
st.markdown('## 🏰 Evil Overlord Inc.')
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
    portrait=portrait_path(speaker.lower())
    stage=render_stage('headquarters',speaker.lower())
    if stage is not None: show_dialogue_stage(stage,speaker,line)
    art, dialogue=st.columns([1,2],vertical_alignment='center') if stage is None else (st.container(),st.container())
    with art:
        if stage is not None: pass
        elif portrait is not None: st.image(str(portrait),width=220)
        else: st.markdown('### '+speaker)
    with dialogue:
        st.caption(f'Scene {st.session_state.opening_step+1} of {len(opening)}')
        if stage is None: st.chat_message('assistant').write('**'+speaker+':** '+line)
        next_col, skip_col=st.columns(2)
        if next_col.button('Continue story'):
            st.session_state.opening_step+=1;st.rerun()
        if skip_col.button('Skip introduction'):
            st.session_state.opening_step=len(opening);st.rerun()
    st.stop()
st.caption('Mission: A Crown for a Clown · Steal the royal crown and return to headquarters.')
if s.won:
    st.markdown('## 👑 A Crown for a Clown — Victory')
    st.success('You returned to Black Dominion HQ with the royal crown. Part I complete!')
    st.write('Mordecai: Against several thousand possible outcomes, you actually succeeded.')
    st.write('Gribble: Excellent! Now, about my commission...')
    if st.button('Start over'):
        st.session_state.clear();st.rerun()
if st.sidebar.button('Save locally'):gm.save('savegame.json')
if Path('savegame.json').exists() and st.sidebar.button('Load local save'):
    st.session_state.gm=GameMaster.load('savegame.json');st.session_state.talk=None;st.session_state.pending_order=None;st.rerun()
with st.sidebar.expander('AI settings'):
    provider=st.selectbox('Dialogue provider',['ollama','offline','openai'])
    os.environ['LLM_PROVIDER']=provider
    if provider=='ollama':
        os.environ['OLLAMA_MODEL']=st.selectbox('Local model',['qwen3:4b','qwen3:8b'])
from ui.panels import scene, exploration, advisors, journal, lab
st.subheader(LOCATIONS[s.location][0])
st.caption(LOCATIONS[s.location][1]+' · '+str(gm.clock))
st.markdown(f'**Gold:** {s.gold}　 ·　 **Suspicion:** {s.suspicion}　 ·　 **Turn:** {s.turn}')
pages=['Scene','Explore','Advisors','Journal','AI Lab']
page=st.segmented_control('Navigate',pages,default='Scene',selection_mode='single',label_visibility='collapsed') or 'Scene'
if page=='Scene': scene(gm,provider)
elif page=='Explore': exploration(gm,provider)
elif page=='Advisors': advisors(gm,mode)
elif page=='Journal': journal(gm)
else: lab(gm)
