# Optional Packet Race exercises

Can your laptop hear a network update, read a whiteboard and turn both into a quiz? Try to beat Gemma's prediction. Then build the pipeline with a partner.

## Start in a browser

Start in the **PacketRace** folder. Double-click **Packet Race.html**. Choose voice note 01 and press play, then **Replay Gemma’s run**. Pick a route. Play note 02 before looking at the code. What changed? Both notes use the same picture.

The standalone file uses actual recorded model outputs. No account, internet connection, Python installation or model download is needed. The race is a slow-motion animation of a simplified network. It treats each arrow as a fixed one-way delay and adds the two delays. There is no traffic, queuing or packet loss.

**Build it** opens six projected steps for the second note. Use the left and right arrows. **How it works** shows the current run's inputs, tool arguments, Python excerpts, and timings. The drawer keeps predictions hidden until the race ends.

## Try voice and image in one request

Choose note 02 and click **Try voice + image in one call** below the board. Play the audio, then choose **Quote the speaker and show the sums**. Compare the result with **Answer without a transcript**. Switch notes or models on the race screen. Replay has 24 saved examples. Selecting Live on the race screen sends a new local request each time you press the send button. This view can reveal the race answer.

In combined.py, one local chat request contains a PNG, a WAV and a text instruction. The app supplies no transcript, route data or earlier messages. The output can include a transcript when the prompt asks for one. The response alone cannot establish how the model processes speech internally. The app shows any proposed tool call without executing it.

Run `python3 combined.py --model E2B --note 2 --style guided` to inspect one live response. Try full, short or tool for alternative prompts. The feature was tested with local Ollama 0.40.22. Support for mixed input varies by runtime. Use the offline captures if the installed version cannot handle the audio.

The guided E2B captures quote all three updates and select the right winners. Some omit requested fields. The guided E4B captures omit full transcripts and miss the second winner. With the short prompt both sizes invented closures on note 02. Prompt and output format differ from the regular three-call race, so these examples cannot isolate the effect of combining inputs.

## Where did the answer go wrong?

Follow **Voice**, **Image** and **Decision** on the race screen. Three independent requests use the same model. Audio supplies a transcript. The PNG supplies three route names and six delays. The final request gets both outputs as text and proposes the closures and a winner. It sees neither the original audio nor the original pixels. There is no conversation history from the previous race.

After voting, compare the model's pick with the minimum computed by Python. For the supplied notes the server checks all six delays and the list of closures against the exercise. The transcript is displayed for you to inspect. For microphone input, you must also check the closures yourself. The app keeps the latest live result for each bundled note and model in memory until the page reloads.

On note 02, open **Why did the replay pick River?** under the image. The three experiments are optional. The experiments are recorded separately even when you reach them from a live run. We repeated the original task three times on each model. We also changed only the order of the rows in the last prompt. Each model selected Hill in three of six orders. In a separate task E4B reported 12, 9 and 16 but chose River. When Python supplied totals as input, both picked Hill in the recorded trial. The original call returned only closures and a choice, so we cannot reconstruct an internal calculation from that call.

The exact test inputs and outputs are in recordings/*-probe.json and recordings/*-totals.json. To rerun the experiments with both models installed, create a new empty folder named results and run `python3 diagnose.py results`. This leaves the workshop captures intact. A successful live pick is useful evidence too. Compare its inputs and output with the saved run.

## Optional follow-up after the workshop

Use Python 3.9 or later. On Windows substitute `py -3` for `python3`. Open a terminal in the folder containing build.py. No pip install.

**Minutes 0–5.** Run two races and swap predictions. Compare the answer in the note with the evidence on the board. Run `python3 lesson.py 2` to see the whole recorded example, including the starter key.

**Minutes 5–12.** In build.py replace the three `None` values, one at a time. Save and run `python3 build.py` after each edit.

1. Set `words = gemma.hear(audio)`. You should see a transcript about all routes being open.
2. Set `routes = gemma.see(image)`. Check each of the six numbers against assets/board.png.
3. Set `quiz = gemma.quiz(routes, words)`. Look at the offline list and the prediction. Is the prediction correct?

Try `python3 build.py --note 1` and `python3 build.py --note 2 --model E4B`. These use the same student code with different recordings. The recorded inputs must match. The live implementation is in model.py. The lab.py adapter lets you call the same methods for Replay and Live.

**Minutes 12–20.** Run `python3 challenge.py`. Two passing cases are the intended start. Edit only `choose` in challenge.py. Work with the rows you receive, even if their order or values change.

- Exclude offline routes. Among the others, return the name with the smallest sum of both arrow delays. If there are no candidates, leave the original prediction as a temporary fallback. Run the checks again. Expect four passes.
- What if every path is down? Return the string `'None'` in this case. Run the checks again. Expect five passes.
- Rerun `python3 build.py`. Your key should disagree with Gemma on note 02. For a worked example, see Build it steps 4–6 or `winner` in rules.py.

**Minutes 20–25.** Run `python3 server.py --student` and keep the terminal open. Visit [the local race](http://127.0.0.1:8791) and use Replay. Your function's result appears next to the reference answer after the race. Refresh after changing the code. The standalone HTML always uses the packaged reference key. Stop the server with Ctrl+C.

Extra challenge: make a fourth check of your own. What if two routes tie? The current reference uses the first minimum. How would you show both?

## Make the agent cheaper and test its limits

Open **Optimize** and choose **More examples** in the browser. Use the arrow keys to step through a separate recorded comparison on Gemma 4 E2B. The original race keeps the prediction so you can compete against it. The optimized path runs in compare.py.

1. Run `python3 compare.py`. The first two rows use the same original model outputs. Compute the minimum in Python to fix the second answer. Compare this with a second pipeline that reads the board once per image hash and model, then asks only which routes are closed. Inspect Session.observe in agent.py. For three notes, count the calls by hand.
2. Run `python3 stress.py`. The 16 text probes test only the closure step. The predicted closure for a slower route is wrong. Run `python3 stress.py --guard`. Find needs_review in agent.py. The added check catches explicit timing units. Try a report like “River got slower” and explain why the check alone is insufficient. A Python None in the probe output means review, while [] means all routes are open.
3. In compare.py find simulate. Change the second attempt from delivered to rejected before send. Run the comparison again. What stops the loop? A timeout has a different meaning. Check the outcome before considering another send. All delivery outcomes are simulated.

To repeat the inference with local E2B, use `python3 compare.py --live`. To save a separate run, add `--save new-run.json`. The replay uses recordings/comparison.json. To see fresh raw responses for the text probes, run `python3 stress.py --live`.

The measured run used three synthetic notes on one reviewed board. The direct prediction got 2/3 winners right. Computing the answer from the same outputs got 3/3. The optimized version also got 3/3, with 7 calls instead of 9 and 1,004 reported chat tokens instead of 2,291. Audio requests count toward calls. Their token usage was unavailable. The difference measures chat tokens only, with no estimate of dollars, energy or speed. The scores use expected winners only after each decision. The board check uses the known diagram. The timing check was added after seeing the failed probe and retested on the same examples. New boards, speech errors and plausible but incorrect reports still need review.

## Live mode, if the model is already available

Open Ollama and check `ollama list`. We used Ollama 0.40.22 on a Mac with 48 GB memory and the tags `gemma4:e2b-it-q4_K_M` (4.6 GB download) and `gemma4:e4b-it-q4_K_M` (6.6 GB). Only one is needed. Those are download sizes. We have not tested an 8 GB laptop. Use Replay if setup or performance gets in the way.

Run `python3 server.py` or use the student server above. Choose **Live on this laptop** and the installed model. Use a supplied voice note or **Use my voice**. Allow microphone access only if you want to record. Say “River is offline” or “All routes are open” in English. Stop within 12 seconds. Listen back and press **Run Gemma locally**. For your own voice, check both the transcript and the parsed closures. The app cannot independently verify what you meant. It accepts closure updates only, not new delays. Start over to discard the clip. The app sends audio only to the local server, which forwards it to local Ollama. The app does not write microphone clips to disk.

For a single live terminal trace run `python3 model.py E2B 1` (zero-based note index, so 1 means note 02). Or complete build.py and run `python3 build.py --note 2 --live` (one-based). The local Ollama port defaults to 11434. Override OLLAMA_PORT if required. The server's URL must use 127.0.0.1. Missing model, unsupported transcription endpoint, refused microphone or invalid inputs? Try the included voice notes or select Offline replay.

## What the model does

1. Ollama's local transcription endpoint receives a WAV. Gemma produces English text.
2. Gemma sees the whiteboard as PNG pixels. Its native `read_routes` tool call supplies names and timings. Neither the row names nor delays appear in the extraction prompt.
3. The transcript and extracted rows go to a third request. Gemma proposes a `build_quiz` tool call with the unavailable routes and its predicted winner.
4. Python validates the calls against this exercise's known board and, for bundled notes, known closures. The answer key computes the fastest open route from the extracted rows. The browser supplies the quiz layout, uses the names as choices and animates the packets. The board positions and question template are fixed. The model does not write executable code.

The six captures use one generated whiteboard and three synthetic English notes. The six race files contain transcripts, tool responses, input hashes and historical timings. The additional experiment files contain their own inputs and results. Each timing includes local request overhead and may include loading. The app makes no paid inference calls. The local model still processes tokens and uses the computer's resources. These examples are a teaching aid, not a general accuracy benchmark.

Run `python3 -m unittest -v` to check the fixtures, validation and offline build. Run `python3 package.py` to rebuild the standalone HTML from index.html, recordings and source. Use the server or the built file rather than opening index.html directly.

## Credits and references

Niural AI Labs, DevFest Nepal 2026. The synthetic teaching image was generated with ImageGen. The English clips use local Kokoro speech synthesis. Inter is bundled with its OFL license in assets/. No Gemma weights are included.

- [Google DeepMind Gemma 4 model card](https://gemma.ai/models/gemma-4/model-card/)
- [Google's on-device agent examples](https://developers.googleblog.com/en/bring-state-of-the-art-agentic-skills-to-the-edge-with-gemma-4/)
