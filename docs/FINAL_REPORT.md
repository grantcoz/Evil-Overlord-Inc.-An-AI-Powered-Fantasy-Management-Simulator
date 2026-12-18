# Evil Overlord Inc.: An AI-Powered Fantasy Management Simulator
Brendon Cozzens | CPSC 481: Artificial Intelligence | California State University, Fullerton | December 18, 2026

## 1. Problem statement
Traditional scripted games constrain interactions to predetermined branches. This project investigates how classical AI planning, probabilistic reasoning and natural-language interaction can support a reactive fantasy management game without allowing generated dialogue to corrupt game rules. The player is accidentally summoned to replace a missing Dark Lord and inherits a dysfunctional organization. The implemented Part I mission, A Crown for a Clown, requires obtaining the royal crown and returning to headquarters. Players can gather intelligence, purchase a disguise, commission magic, bribe a contact or help a guard. The objective is a playable vertical slice with inspectable AI decisions, not a complete commercial campaign.

## 2. Approach
The original contribution is a custom Virtual Game Master (VGM) integrating symbolic rules, stochastic outcomes, specialist algorithms and persistent world state. It is a model-based hybrid AI agent rather than a trained neural network. The deterministic planning state contains location, gold, inventory and mission flags; the live state additionally tracks suspicion, turn and narrative history. Actions have explicit preconditions, effects and nonnegative weights. The goal is possession of the crown at headquarters.

Mordecai implements breadth-first search (BFS), depth-first search (DFS), uniform-cost search (UCS) and A*. BFS minimizes action count; DFS explores deeply without an optimality guarantee; UCS prioritizes accumulated cost g(n); A* uses f(n)=g(n)+h(n). The heuristic estimates remaining travel and crown acquisition/escape costs using a relaxed location graph. Search keys omit suspicion and turn because they do not determine legal actions in the deterministic planner. Action weights are abstract costs, distinct from gold expenditure. Risk-aware advice supplements deterministic plans with conditional success estimates and cost; these are model estimates, not observed frequencies.

The VGM validates actions and computes success probabilities using p=1/(1+exp(-z)), where z starts at the log-odds of an authored base probability and is adjusted by suspicion and applicable character conditions. For example, scouting begins at 0.78, with suspicion coefficient -0.08, trust coefficient 0.02 and fatigue coefficient -0.025. Advanced modifiers include respect, stress, resentment and energy. Weights are hand-authored, not fitted to training data. For uncertain actions, critical success, success, partial success, failure and critical failure receive probabilities 0.1p, 0.7p, 0.2p, 0.85(1-p) and 0.15(1-p). Outcomes are sampled and applied by the engine; failures can increase suspicion without granting the intended effect.

Gribble uses Beta-Bernoulli inference for offer acceptance. Given prior Beta(a,b) and A accepted and R rejected observations, the predictive probability is (a+A)/(a+b+A+R). A 25-gold offer starts at Beta(4,3), or 57.14% acceptance; five additional acceptances would yield 75%. Expected profit is p times (offer minus 12). These priors are authored and the example is analytical, not a human negotiation experiment.

Archibald retrieves up to two relevant entries from a five-entry authored lore dictionary using token overlap, then supplies relevant context for dialogue. Qwen3 through Ollama supports free-text conversations; offline responses and an authored canon safeguard are available. Natural-language orders must map to legal actions and cannot directly mutate state. Veyra's scouting uses a delayed assignment and probabilistic resolution; successful reconnaissance makes a stealth route available. NPC goals are selected by utility scores for work, rest, socializing and applicable scouting. The advanced VGM also evaluates first actions with 24 Monte Carlo trials per action, a 16-step horizon and adaptive UCS replanning. This abstract rollout excludes autonomous events and delayed scouting and does not modify live state.

## 3. Software description
The active interface is a local browser application served by Python's standard-library HTTP server, with HTML, CSS and JavaScript. The player interacts through dialogue, navigation, advisor panels and an AI Inspector exposing search, probabilities and decisions. The VGM is the authoritative controller for legal transitions, outcomes, encounters, relationships and mission progression. The world contains authored locations, NPC profiles, encounter templates and lore. A Streamlit interface remains an alternative prototype; Pillow supports artwork, pytest supports automated tests, and the optional OpenAI library supports an alternative dialogue provider. Ollama and Qwen3 are external pretrained components, not original trained models.

Architecture (logical input/output relationships):
    Player <-> Browser interface <-> Virtual Game Master
                                      |-- Search / Mordecai
                                      |-- Bayesian inference / Gribble
                                      |-- Lore + dialogue / Archibald <-> Qwen3
                                      |-- Scouting / Veyra
                                      |-- World state, encounters, NPCs
                                      +--> AI Inspector --> Player

Repository layout: ai/ contains VGM and character logic; game/ contains mission rules, state and advisor algorithms; ui/ contains interface code; data/ and assets/ contain authored game content and artwork; evaluation/ contains experiment scripts and CSV results; tests/ contains correctness checks. immersive.py launches the active interface; requirements.txt lists dependencies. No external training dataset is required. Run python -m pip install -r requirements.txt, python -m pytest -q, and python immersive.py. Open http://127.0.0.1:8765/ if necessary. Offline dialogue avoids the need for model installation or API credentials.

## 4. Evaluation
A single presentation benchmark compared deterministic search from the initial mission state. The recorded values were:

| Algorithm | Actions | Cost | Counted nodes | Runtime (ms) |
|---|---:|---:|---:|---:|
| BFS | 6 | 13 | 177 | 7.30 |
| DFS | 6 | 14 | 12 | 0.56 |
| UCS | 8 | 12 | 368 | 14.67 |
| A* | 8 | 12 | 46 | 2.91 |

The implementation counts processed nodes including the goal. A* matched UCS's cost while processing 87.5% fewer nodes and taking about one-fifth of its measured runtime. DFS was fastest in this particular run but had the highest cost. These are individual timing measurements, not averages or guarantees of performance across scenarios.

A second experiment used evaluation/run.py and the committed evaluation/results.csv. Thirty seeded trials per algorithm (seeds 0-29) ran the AdvancedMaster with adaptive replanning and a maximum of 40 action iterations. Optional encounters were not actively pursued. DFS was not included in this experiment.

| Algorithm | Wins / trials | Mean turns | Mean action cost |
|---|---:|---:|---:|
| BFS | 30/30 | 9.87 | 18.70 |
| UCS | 30/30 | 8.80 | 13.63 |
| A* | 30/30 | 8.80 | 13.63 |

All 90 trials succeeded under these conditions. UCS and A* reduced mean turns by 10.8% and mean action cost by 27.1% relative to BFS. Their equal aggregate results do not establish equivalence in all game states. The experiment measures performance under the authored simulator, not human player performance. The recorded pre-submission development test run passed 33 automated tests; this report does not claim a new test run. Preliminary manual playtesting demonstrated navigation, advisor interaction and encounter outcomes. No controlled human study, probability calibration experiment or quantitative RAG accuracy comparison was completed.

## 5. Conclusion and future work
The project demonstrates that a deterministic planning model can be combined with stochastic execution, adaptive replanning and conversational interaction while preserving explicit game rules. A* provided the strongest balance of cost and search effort in the recorded benchmark. The principal challenges were maintaining consistent story facts, preventing generated text from bypassing legal transitions and reconciling deterministic plans with uncertain live outcomes. Future work includes broader player testing, more diverse starting states and seeds, repeated timing benchmarks, systematic heuristic verification, calibrated probability models, quantitative lore accuracy and latency tests, improved NPC autonomy and additional campaign chapters.

Post-presentation status: the report documents the current main-branch implementation and committed evaluation CSV. The presentation results remain consistent with the committed aggregate outcomes. No additional gameplay changes after the presentation are asserted here because the exact post-presentation change history has not been independently established.

## 6. References and source availability
Russell, S. and Norvig, P. Artificial Intelligence: A Modern Approach, 4th ed., Pearson, 2021 (general AI background).
Hart, P. E., Nilsson, N. J., and Raphael, B. A Formal Basis for the Heuristic Determination of Minimum Cost Paths. IEEE Transactions on Systems Science and Cybernetics, 4(2), 100-107, 1968 (A* background).
Python documentation: https://docs.python.org/3/
Ollama documentation: https://docs.ollama.com/
Qwen3 model: https://ollama.com/library/qwen3
pytest documentation: https://docs.pytest.org/
Project source code, authored data, assets, README and evaluation results:
https://github.com/grantcoz/Evil-Overlord-Inc.-An-AI-Powered-Fantasy-Management-Simulator
