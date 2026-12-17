# Building AI Agents When Every Cent Counts

Niural · DevFest Nepal 2026 · Friday, December 18 · Islington College, Kathmandu

Can a small local model save the right session when the first write disappears? You'll run a real model against a fictional conference schedule, inspect its decisions and improve the code around it. Every run starts with an empty in-memory agenda.

**Helping participants?** Start with the [floor guide](ENGINEERS.md) for setup checks, expected IDs and troubleshooting. See the [live comparison](RESULTS.md) for measured tokens, timing and missed goals.

**Reviewing with a coding agent?** Start with [AGENTS.md](AGENTS.md) for the test sequence, file map and expected failures.

**Trying the lab on a smaller laptop?** You can do the entire coding exercise in Replay without downloading a model. From the extracted folder, run `python3 lab.py` (Windows: `py -3 lab.py`), open [the lab](http://127.0.0.1:8787) and select **Replay**.

**Compare three requests.** With the lab running, open [the five stages](http://127.0.0.1:8787/progress). Each step runs all three requests using Replay. Expand any request to see its trace. The separate coding exercise in `challenge.py` runs in your terminal. Its edits do not change the browser.

**Try the optional receipt demo.** Run `python3 receipt/server.py` in another terminal and open [the expense draft](http://127.0.0.1:8790). Choose Replay for an offline run without weights. Toggle **Drop first total** to compare a clean fill and a repair. See [the receipt guide](receipt/README.md) for live mode.

## Before the workshop

Bring a laptop, charger, browser and [Python 3.9+](https://www.python.org/downloads/). Select **Code → Download ZIP** on GitHub and extract the files. Open a terminal in the extracted folder. No pip packages, API key or account required.

**Live track** — Install and start [Ollama](https://ollama.com/download) before coming. Allow about 6 GB of free disk space for the runtime and model. Use this exact [quantized tag](https://ollama.com/library/gemma4:e2b-it-q4_K_M) to avoid larger variants.

```sh
ollama pull gemma4:e2b-it-q4_K_M
python3 lab.py
```

On Windows use `py -3 lab.py`. Open [the lab](http://127.0.0.1:8787) and run task 1. If Ollama isn't running, open the app or run `ollama serve` in another terminal. The first run loads the model. The model download is 4.6 GB. We’re targeting laptops with 8 GB of RAM, but we haven’t verified that configuration yet. Test a live task before the workshop.

**Replay track** — Skip Ollama. Run the same Python command and select Replay. The harness runs locally against recorded Gemma responses for the exact request. Time and token counts are from the recording. No Internet required once the files and Python are available. Changed prompts require live mode.

**Optional guided Replay** — Open [Compare all three tasks](http://127.0.0.1:8787/progress) with the lab running. Run each stage once to build a scoreboard. Compare the chosen ID, the saved ID and the expected ID for each request. Open any request to see the trace. Select a completed stage to review it. Each stage keeps all earlier changes and starts each task with a fresh agenda.

## Your 25-minute challenge

Start with **First save lost**. The model chooses the session. Python simulates the save, including the failure, and grades the final agenda. No registration leaves your laptop.

**0–5 minutes. Find the first failure.** Run task 1 with all switches off. Compare the acknowledgement with the agenda. Switch to **Saves work** as a control, then restore **First save lost**. Turn on verification, context trimming and reuse one at a time. Which change fixed the booking? Which reduced the model calls?

**5–13 minutes. Write a retry.** In a second terminal run `python3 challenge.py`. The three failures are intentional. Edit only `save_verified` in a text editor. After each save, check that the requested ID appears in `read_agenda()`. Stop as soon as it does. Allow two attempts in total. Return False if both attempts fail. Run the command again. An unrelated item already exists, so checking that the set is nonempty won’t work.

**13–16 minutes. Compare code.** Run `python3 solution.py` and compare the reads and saves with yours. What happens if you return False inside the loop? In this tool, saving the same ID twice has the same effect as saving it once. Retrying an arbitrary operation can have different consequences.

**16–21 minutes. Find the second failure.** Swap keyboards. Leave the first three switches on and the final one off. Run tasks 2 and 3. If task 3 succeeds on your laptop, select Replay to inspect our recorded failure. Check the times and formats. Can a correct save still mean the wrong booking?

**21–25 minutes. Fix the choice.** Enable **Limit valid actions**. Inspect the remaining IDs. Try to complete each task in fewer than 200 tokens. Then lose every save. Explain why stopping can be the correct behavior even when the booking fails.

## Terminal walkthrough

Run commands from this folder. Windows users can substitute `py -3` for `python3`. Only the live track needs Ollama. These commands work offline with the included recordings.

```sh
python3 demo.py baseline --fault none --replay
python3 demo.py baseline --replay
python3 demo.py verify --replay
python3 demo.py trim --replay
python3 demo.py reuse --replay
python3 demo.py reuse --fault always --replay
python3 demo.py limit --task 2 --replay
python3 demo.py reuse --task 3 --replay
python3 demo.py limit --task 3 --replay
python3 demo.py compare --repeat 3 --replay
python3 cost.py
python3 -m unittest -v
```

Remove `--replay` from a demo command for live inference. Each stage keeps the earlier controls. The comparison repeats three fixed requests, so nine passes cover three different requests. Live outputs may vary by runtime. Replay repeats the exact recorded responses, including their timing.

**Optional live extension.** Run `python3 transfer.py`. This compares two filters on six selection requests without saving. The initial function only allows labs. The second one recognizes explicit requests for talks. Try a sentence that rejects a talk or asks for a time outside the schedule. What should the code do if there’s no eligible match? A missing match needs an explicit way to decline the booking.

## Measuring cost

Use (old tokens − new tokens) ÷ old tokens × 100 for two runs that complete the same task. One local rehearsal of task 1 went from 1,618 tokens with verification alone to 178 with all four controls. The saved session was F6 in both cases. The resulting 89% measures model tokens only.

To compare a workload, include failed attempts in the total and divide by completed goals. The ratio is undefined with zero successes. Local API fees are zero. Timing can include model loading and benefit from caching. In `cost.py` the example rates are fictitious. Replace INPUT and OUTPUT with prices per million tokens to model other scenarios.

## Model and data

The Python lab uses a fictional tool and [Google Gemma 4 E2B](https://ai.google.dev/gemma/docs/core/model_card_4). The ZIP contains no model weights, browser credentials or real conference registrations.

Stop the server with Ctrl+C. Browser history for the exercise disappears on refresh.
