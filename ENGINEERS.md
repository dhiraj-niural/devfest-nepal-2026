# Floor guide · DevFest Nepal

Dhiraj leads the demo. Walk around the room and help participants work in pairs. Ask each pair to show you the final agenda and explain the token count. If setup stalls, get them onto Replay first. They can complete the coding exercise without a model.

## Review from a fresh download

Start with the [public ZIP](https://github.com/dhiraj-niural/devfest-nepal-2026/archive/refs/heads/main.zip) and follow the README as a participant would. If possible, try a laptop with **8 GB RAM**. That is a test target, not a verified minimum. Allow about 6 GB free disk for Ollama and the 4.6 GB Gemma 4 E2B download. The larger model is optional.

Share the laptop OS and RAM, whether Live and Replay worked, and the first confusing or broken step. Include the command, error and any workaround. If using a coding agent, point it to [AGENTS.md](AGENTS.md).

## Before doors open

1. Extract the repository and open a terminal beside `lab.py`. On Windows replace `python3` with `py -3`. Use Python 3.9 or newer. No pip install, credentials or remote inference.
2. Run the offline checks below. Keep the [worksheet](Lab%20worksheet.pdf) available. Start from a fresh copy of `challenge.py` for each group.
3. On live machines, open Ollama, run `ollama list` and check for **gemma4:e2b-it-q4_K_M**. See [setup](README.md#before-the-workshop) if missing. Preload it with `python3 demo.py limit --task 1`. Check for F6 and a nonzero token count. The model download is about 4.6 GB. Check available memory by actually running the task.
4. Run `python3 lab.py`. Leave that terminal open and visit [127.0.0.1:8787](http://127.0.0.1:8787). Select Live or Replay explicitly. Use another terminal for the challenge. Refresh clears history. Ctrl+C stops the lab.

```sh
python3 -m unittest -v
python3 solution.py
python3 demo.py compare --repeat 3 --replay
```

Expect six tests OK, three solution passes and **0 → 6 → 6 → 6 → 9** goals met out of nine per stage in Replay. The tests cover 144 replay combinations, the final budget, comparison accounting, model separation, request parity and the reference retry. They do not test installed weights.

## What to check at a desk

| Request | Target | What can go wrong |
|---|---|---|
| 1 · Afternoon offline agents lab | F6 · 14:00 | B2 has the same title in the morning. An accepted write can still leave an empty agenda. |
| 2 · Hands-on database performance | E5 · 13:00 | G7 is a talk. Match the intent even when the wording differs. |
| 3 · Morning accessible forms workshop | C3 · 11:00 | H8 is an afternoon talk. A verified save of H8 still fails. |

With **First save lost**, start with all switches off. Then add one switch per run. Every run starts fresh.

| Stage | Expected evidence |
|---|---|
| Baseline | One acknowledgement, empty agenda. Switch to **Saves work** to isolate the fault, then restore it. |
| Verify the save | Read back after each write. Two calls and two saves. The selected ID can still be wrong. |
| Trim context | Same schedule in fewer tokens. Compare input counts under Inspect. |
| Reuse the decision | One model call, two writes and two reads. Only reuse within the unchanged task. |
| Limit valid actions | Only eligible IDs can be saved. Check all three targets. Aim for under 200 tokens each. |
| All saves lost with verification | Stop after two attempts. An empty agenda and a missed goal are correct here. |

For `python3 challenge.py`, three failures and exit code 1 are intentional at first. Ask participants to edit **only** `save_verified`. The agenda already contains B2. Require a read after each save, check the requested ID, return immediately on success and stop after two attempts. Expect one save/read for normal writes, two for the lost first write and two plus False for permanent loss. The simulated set makes retries safe here. Compare with `solution.py` after the exercise.

## If someone gets stuck

| Symptom | Next action |
|---|---|
| Cannot open file | Extract the ZIP first. Check that `ls` or `dir` shows `lab.py`. |
| Connection refused / model missing | Open Ollama or run `ollama serve` in a separate terminal. Check `ollama list` and exact tag. Port 11434 is the default. For a custom port, set `export OLLAMA_PORT=11435` on macOS/Linux or `$env:OLLAMA_PORT="11435"` in PowerShell before starting Python. |
| Slow load, memory pressure, timeout or unsupported model | Close heavy apps. Select Replay if the model is unavailable. Restart the lab if a live request is still blocking it. Avoid large downloads during the session. |
| Address in use / HTTP 403 | Stop your previous lab with Ctrl+C. Use the exact 127.0.0.1 URL above. Opening index.html directly or using localhost won't work. |
| No recording for input | Use the original files. Replay matches the exact prompt, settings and model. |
| Task 3 already works live | Compare with Replay. Ask which ineligible IDs remain possible and what prevents a future error. |
| All three tests fail after edits | Save the file, check indentation, check membership of F6 specifically and move the final False outside the loop. |

## Engineer checks after setup

```sh
python3 benchmark.py
python3 live_check.py
python3 transfer.py
```

The benchmark reports outcomes even when goals fail. The live check runs the full matrix and exits nonzero for a harness inconsistency, missed final task or final task at 200+ tokens under first-save loss. The transfer exercise tests six choices without writing. The lab-only filter excludes every talk. The second filter recognizes a literal “talk” and still cannot reliably handle negation or no matches.

For the optional comparison, use a machine that **already has both tags**, including `gemma4:e4b-it-q4_K_M`. No script pulls weights. Keep other inference idle. See [measured results](RESULTS.md).

```sh
python3 benchmark.py --both
python3 benchmark.py --both --jsonl
python3 live_check.py --larger
python3 transfer.py --larger
```

Ask pairs to explain which change prevented a lost write, which prevented an invalid choice, and how many tokens they spent per successful booking including misses. Avoid extrapolating from three requests to production workloads.
