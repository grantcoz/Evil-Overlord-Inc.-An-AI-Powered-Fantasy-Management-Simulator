# Presentation build

Run from the repository root with `python -m streamlit run app.py`.
Use Presentation mode for seed 42, Normal for a random seed. Choose Ollama Qwen3 4B or 8B, or offline dialogue. New game resets the session. Save/load uses the existing local savegame.json.

## Recording route
Skip or complete the introduction. Show Archibald dialogue, then issue "Travel to Main Square" and confirm. At HQ the developer inspector can compare planning algorithms and evaluate contingency policies. For a simple heist, travel square → downtown, buy disguise, return square → castle gate, enter using disguise, take crown, escape. Retry failed actions if legal. No outcomes are forced.

## Architecture
app.py remains the UI composition root. ui/presentation.py handles session construction, portrait lookup and read-only advice. ui/inspector.py renders evaluation controls. ai/advanced.py and its parent controllers remain authoritative for mechanics. ai/orders.py restricts language-model proposals to legal actions and revalidates on execution.

## Assets
Place authored PNGs in assets/characters/<profile_id>/<emotion>.png. Missing expressions fall back to neutral; missing neutral portraits are omitted. Do not treat the manifest as completed artwork. All authored NPCs can use this convention; procedural NPCs may lack artwork.

## Validation
Run python -m pytest -q. The presentation tests cover seeded reproducibility, invalid commands, read-only advice, missing portraits and a live-engine heist route. The fixed seed does not make language-model text deterministic. Simulation results are abstract estimates, not measured real-world success rates.

## Next development
Extract dialogue and exploration panels, introduce versioned saves, add background assets and authored character expressions, unify provider configuration per session, and expand evaluation. Do not replace the working engine with a scripted demo.
