# Presentation demo — A Crown for a Clown
Run from this folder: `python -m pip install -r requirements.txt`, then `python -m streamlit run app.py`. Tests: `python -m pytest -q`.

## 3–4 minute walkthrough
1. At HQ, click Compare all four algorithms. Explain BFS minimizes actions, DFS is a baseline, UCS minimizes weighted cost, A* uses a relaxed lower bound. Cost is an authored action weight, not gold. Runtime varies.
2. Travel to Main Square, then Tavern. Help the guard in the encounter. Compare plans again; a contact is now available. The encounter is scripted for reliable presentation, not randomly sampled.
3. Open Gribble's Bayesian lab. Change offer and observed acceptances/rejections; explain Beta-Bernoulli posterior and expected profit. Priors are illustrative, not learned from real data; lab does not execute purchases.
4. Open Archibald's retrieval lab and ask about the missing Dark Lord. Show source passages. This is lexical retrieval only; no LLM or full RAG. Try a typed question in the dialogue panel to show keyword intent routing.
5. Travel to Main Square, Castle Gate, choose contact entry, take crown, escape. Reset via sidebar to repeat or demonstrate magic/disguise/scouting routes.

## Scope
Offline demo with existing Archibald art; other scenes are text. No API key needed. No full LLM, persistent saves, or faction relationship system. Existing repository files outside this package are unchanged. UI requires Streamlit; automated engine tests run independently.
