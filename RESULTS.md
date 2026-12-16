# What the harness changed

Both models lost every booking when the first write disappeared. The larger model made a better choice on one request. Neither model could make the simulated storage system reliable on its own.

## Live rehearsal · 16 December 2026

Three fixed requests, each repeated three times per stage. The first save always returns “accepted” without storing anything. The grader checks the final agenda against the expected ID. The five stages add controls cumulatively. [Raw trials](measurements.jsonl) include choices, expected IDs, agendas, model digests, input and output tokens and elapsed seconds.

| Model | Cumulative stage | Passed | Input | Output | Total | Tokens per success | Median seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| E2B | baseline | 0/9 | 7,185 | 99 | 7,284 | — | 0.155 |
| E2B | verify | 6/9 | 14,370 | 198 | 14,568 | 2,428.0 | 0.291 |
| E2B | trim | 6/9 | 2,994 | 234 | 3,228 | 538.0 | 0.302 |
| E2B | reuse | 6/9 | 1,497 | 117 | 1,614 | 269.0 | 0.153 |
| E2B | limit | 9/9 | 1,497 | 117 | 1,614 | 179.3 | 0.137 |
| E4B | baseline | 0/9 | 7,185 | 72 | 7,257 | — | 0.198 |
| E4B | verify | 9/9 | 14,370 | 144 | 14,514 | 1,612.7 | 0.312 |
| E4B | trim | 9/9 | 2,994 | 144 | 3,138 | 348.7 | 0.376 |
| E4B | reuse | 9/9 | 1,497 | 72 | 1,569 | 174.3 | 0.188 |
| E4B | limit | 9/9 | 1,497 | 72 | 1,569 | 174.3 | 0.171 |

## What to show on stage

1. **Inspect the empty agenda.** E4B chose F6, E5 and C3 correctly even at baseline. All nine writes disappeared. Reading back and retrying once recovered all nine. E2B recovered six.
2. **Inspect the wrong agenda.** On task 3, E2B saved H8, the afternoon talk, in all three verify runs. It kept doing so after trimming context and reusing the choice. Limiting the allowed IDs to morning labs B2 and C3 left the model to choose the topic. It selected C3 three times. E4B already chose C3 without this filter.
3. **Count misses as spending.** E2B went from 14,568 tokens for six successes with verification to 1,614 for nine with all controls. That is 88.9% fewer total tokens. Reuse halved the trimmed token count. The final filter raised success without adding tokens here. Across the final nine bookings E4B used 45 fewer tokens than E2B, while E2B had lower median elapsed time.
4. **Check a fair single task.** On task 1, both E2B configurations saved F6. Verification alone used 1,618 tokens and all controls used 178. Local inference incurred no API fee. These counts do not measure dollars or energy. The rates in `cost.py` are hypothetical.

## Reproduce and interpret

Run `python3 benchmark.py --both` with both models already installed. Add `--jsonl` for individual trials. Each invocation performs fresh inference. See the [floor guide](ENGINEERS.md) for controls and additional tests.

- Apple M5 Pro, 48 GB unified memory, Python 3.9.6, Ollama 0.40.22 on loopback. Gemma 4 tags `e2b-it-q4_K_M` and `e4b-it-q4_K_M`. Same JSON schema, temperature 0, seed 42, thinking disabled, 2,048-token context and 32-token output cap.
- E2B ran first, then E4B. One warm-up request per model was excluded. Times sum local HTTP call durations for each task including retries, then take the median across the nine tasks in that stage. Prompt caching, hardware and execution order can affect timing. Trimming tokens did not consistently reduce latency.
- Tokens per success include all failures in the numerator. Zero successes leave that metric undefined. These are three distinct cases on one machine. Repetition does not establish production reliability or performance on an entry-level laptop.

## Additional live checks

- The full matrix covered 3 requests × 16 switch combinations × 3 save behaviors per model. All 144 runs per model matched the harness checks for attempts, tool and model calls, persistence and grading. For each model, 72 runs were expected to leave the agenda empty. Among the other 72, E2B saved 60 correct and 12 wrong IDs, all H8 instead of C3 with the filter off. E4B saved 72 correct IDs.
- The final first-loss tasks used 178, 182 and 178 tokens on E2B and 173, 177 and 173 on E4B. Both stayed under 200 on each task.
- In the separate six-request selection exercise both scored 3/6 under the lab-only rule and 6/6 when the filter allowed requested talks. These checks do not simulate saving.
