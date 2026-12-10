import streamlit as st
from game.part1 import plan
from game.advisors import negotiate, retrieve

def render_inspector(gm):
    s=gm.state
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
