# Presentation release — Evil Overlord Inc.

**Main launch:** `python immersive.py` then open `http://127.0.0.1:8765/`. The game auto-opens the browser when launched normally. **Fallback:** `python -m streamlit run app.py`.

**Prerequisites:** Python with `pip install -r requirements.txt`. For optional offline-hosted LLM dialogue, install Ollama and `ollama pull qwen3:4b` (or `ollama pull qwen3:8b`). Dialogue provider and model are selectable in the game Settings panel. `offline` returns scripted character dialogue without a model. AI planning, Bayesian inference, state transitions and probabilistic action outcomes run in Python regardless of dialogue provider.

**Presentation mode:** New Game → Presentation starts a seeded session (42). Normal mode uses a fresh random seed. Neither mode forces mission outcomes. Local Ollama responses themselves may vary.

## 30–45 second edited recording

Record a longer, uninterrupted complete heist first, then cut it into a 40-second highlight reel. Make clear in narration that footage is edited and mechanics are real, not scripted successes.

- **0–5s:** Intro dialogue and player choice. Four characters introduced quickly through cuts.
- **5–11s:** AI Inspector → Algorithms → Calculate plan / Compare searches, with real costs, expansions and runtimes.
- **11–17s:** Short dialogue with Archibald or Mordecai. Choose Qwen3 4B for faster response, or the offline provider for a reliable fallback. Do not attribute scripted fallback to the LLM.
- **17–27s:** Explore → Travel to Main Square → Downtown → purchase disguise. Show live action probabilities and outcomes.
- **27–35s:** Main Square → Castle Gate → enter using disguise → take crown. Continue/retry according to real outcomes.
- **35–40s:** Escape to headquarters and show the victory state.

## Reliable heist route
- Skip/finish the introduction.
- Travel to **Main Square**; travel to **Downtown**; buy disguise (30 gold); return to **Main Square**; travel to **Castle Gate**.
- Choose **Enter using disguise**, then **Take the crown**, then **Escape to headquarters**. Probabilistic failures consume turns and may add suspicion. Retry a legal action if it fails. The game does **not** guarantee the first attempt succeeds.
- Optional alternate strategy: from Main Square visit the Crooked Tankard and help the guard, then use the contact entry route. Make separate video cuts to demonstrate alternatives; don't portray them as a single continuous successful route.
- Use **AI Inspector → Algorithms** to show real search metrics; **Probability** to show current action estimates and Bayesian negotiation; **Reasoning** for actual game history; **Evaluation** to run contingency rollouts.

## Evaluation
`python -m evaluation.run` regenerates `evaluation/results.csv` (30 seeds each BFS, UCS, A*). This synthetic seeded simulation approximates mission outcomes; it does not benchmark human performance or the language model. Use `python -m pytest -q` and separately verify the new browser frontend.

## Presentation narrative (4 min)
1. **Problem and story (20 s):** meaningful player decisions in a comedic fantasy management game; steal crown as accidental overlord.
2. **Architecture (40 s):** browser UI → Python authoritative Game Master → specialized AI systems → validated transitions → updated UI. LLM cannot modify state.
3. **Techniques (45 s):** custom state-space search BFS/DFS/UCS/A*, logistic success estimates with sampled outcomes, Bayesian negotiation, retrieval-grounded character dialogue and delayed scouting.
4. **Original contribution (35 s):** integration of specialist reasoning into an adaptive VGM and branching heist with state validation/replanning.
5. **Recorded game (40 s):** narrated 30–45 second edited demo.
6. **Evaluation and limitations (60 s):** 90 recorded seeded experiments, 30 each BFS/UCS/A*. All successful in the previously tracked CSV. Mean turns approximately 9.87 BFS vs. 8.80 UCS and A*, a 10.8% reduction. Full LLM factuality benchmarking, additional assets and richer stories are future work.

## Frequently asked questions
- **Why A*?** Weighted search with a relaxed lower-bound heuristic can find low-cost plans while exploring fewer nodes than UCS in the demonstrated state space.
- **Why a VGM?** The VGM centrally validates actions, computes probabilities, samples outcomes and updates world state, even when a dialogue model makes a suggestion.
- **What is original?** The state representation, game rules, specialist integration, search objective and risk model, social dynamics, presentation frontend and empirical comparison.
- **Are dialogue responses deterministic?** No. Seeded game outcomes are reproducible for a fixed sequence, but external model output need not be.
- **What are the limitations?** The current scope is Part I; hand-authored probabilities, simplified RAG, incomplete art for non-essential locations, single-player localhost HTTP, and a small synthetic evaluation benchmark.

**For the recording:** capture the game using macOS Screenshot toolbar (`Cmd+Shift+5`), choose Record Selected Portion, and use a fixed browser size. The short submitted video should be edited from a complete playthrough.
