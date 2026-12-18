# Frozen protocol, before collection

Can a local router report the exact closed set and the fastest available path, or None if all are closed, on every repeated request? Compare sending both media in one request against transcribing the same audio before sending the resulting text and image. Keep the same instructions and tool schema. Also test the app's earlier message ordering. This is a new common contract for comparison, independent of the three training clips.

Cross two boards (one original, one clean with different delays and winner) with all eight closed subsets. Eight new English Kokoro utterances, one per subset. Five seeded repetitions per input and arm at requested temperature 0.3, top_p .95, no thinking. One extra fixed seed zero-temperature block to check the demo setting. E2B primary, E4B replication if time permits. Both Q4_K_M. One worker, warmed model, randomized order within each block. Never retry a failed request for scoring. Model backend may transform input order or decoding settings.

Require one valid route tool with no extra keys, an exact closed list without duplicates, and the correct winner. Count invalid responses, timeouts and abstentions as failures. Also log winner alone, closure correctness, and agreement. Evaluate an alternate policy on the exact same responses that computes the minimum from a human-reviewed routing table and the model's reported closures. No reference closures are used to take this action. Reject invalid calls. This policy assumes known board values. The extra reviewed input is a tradeoff. Offline always means the full current state. No real delivery is evaluated.

Report pass@1, pass@3 and pass^3, all five correct, same response on all five, unweighted over 16 tasks. Use combinatorial estimates without replacement for k=3. Calls per verified success, p50/p95 and total elapsed request time per success. Missing audio token counts disallow whole-pipeline token comparisons. Raw and checked rows share requests. Use strict correctness and calls per update for Pareto comparison. Do not infer population-level significance. The two boards share the eight voice scripts. A fixed Hill response wins 4/8 times on the first board alone without proving any comprehension.

## Exploratory follow-up, added after inspecting partial E2B data

If the map is already trusted, a simpler approach gives Gemma raw speech and the allowed names only. Measure 8 notes × 5 attempts per size. Require a single report_closures call with exactly the right set of known names, no duplicates. The same observation can feed either reviewed map. Count 40 calls and 40 closure evaluations per size. Keep this experiment apart from the primary frontier because it changes the contract, tool, information, and number of independent inputs.

## Reproduce locally

From the extracted PacketRace folder run `python3 audit/score.py` and `python3 audit/voice_score.py` to inspect the captured evidence. The normal workshop runs offline. No model is needed for scoring.

Optional local collection requires the installed model tags and a runtime that accepts WAV plus PNG in the same chat request. Set OLLAMA_PORT if your local server uses a port other than 11434. For example, run `python3 audit/collect.py E2B my-run.jsonl`. The collector opens a new file only. Rerun the same command for E4B with a different output filename. For the exploratory condition use `python3 audit/voice_only.py E2B my-voice.jsonl`. To score fresh data, use a disposable copy of the lab with your files named audit/E2B.jsonl and audit/E2B-voice.jsonl, then run `python3 audit/score.py E2B` and `python3 audit/voice_score.py`. Keep the supplied recordings for the presentation. The reference tests and captions describe those specific historical captures.

Notes 0 through 7 are new synthetic speech from the Kokoro af_heart voice. The PNG under inputs is a programmatically drawn alternate diagram. All named people, external services and actual network activity are outside the simulation.
