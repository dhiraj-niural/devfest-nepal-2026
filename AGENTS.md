# Reviewing the DevFest lab

Read [README.md](README.md) for the participant flow and [ENGINEERS.md](ENGINEERS.md) for expected outcomes and troubleshooting. Use Python 3.9+ from the repository root. On Windows substitute `py -3` for `python3`. The lab uses the standard library.

## First pass without a model

```sh
python3 -m unittest -v
python3 solution.py
python3 demo.py compare --repeat 3 --replay
```

Expect six tests, three passing solution checks and 0, 6, 6, 6 and 9 successful bookings out of nine at successive stages. Check the printed goals. A demo can exit normally with a missed booking. Run `python3 challenge.py` separately. Its three failures and exit code 1 are deliberate in the starter. Preserve the exercise unless asked to solve it.

## Live review

Use `ollama list` to check for `gemma4:e2b-it-q4_K_M`. If absent, report the live check as skipped and continue with Replay. Ask before downloading models or installing software. Use the [engineer guide](ENGINEERS.md) for custom ports and the optional larger-model comparison.

```sh
python3 demo.py limit --task 1
python3 demo.py limit --task 2
python3 demo.py limit --task 3
python3 live_check.py
```

Expect F6, E5 and C3 with fewer than 200 tokens each. Record actual results even if they differ. For the browser flow run `python3 lab.py` and open http://127.0.0.1:8787. Verify the first lost save, the bounded retry and the permanent failure case.

## Where to look

- `lab.py` holds the schedule, grading key, Ollama request, simulated save and HTTP handler. Keep expected answers out of the prompt. `index.html` displays the trace.
- `demo.py` defines cumulative stages. `benchmark.py` measures usage and latency. `live_check.py` checks all 144 combinations. `transfer.py` exercises format selection without saving.
- `replay.json` contains fixed responses keyed by exact request. Avoid `lab.py --record` during review. It writes to that file.
- [RESULTS.md](RESULTS.md) explains the historical run in `measurements.jsonl`. Keep new trial output separate. `cost.py` uses illustrative rates.

Report OS, RAM, Python and Ollama versions, model tag, live versus replay, commands, expected and actual outcomes, and any step a participant could not follow. Include tokens and latency for live runs. Flag whether an 8 GB machine was actually tested.
