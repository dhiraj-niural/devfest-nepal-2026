# Sketch Arcade

Gemma 4 E2B turns a short idea into a playable catch game. One request assigns the roles and names the game. Three more requests draw the objects as SVG. The browser extracts the strokes and runs a fixed game with no model calls during play.

## Play without installing anything

[Download the offline game](https://github.com/dhiraj-niural/devfest-nepal-2026/raw/refs/heads/main/SketchArcade/Sketch%20Arcade.html) and open **Sketch Arcade.html** in a browser. You can also find it inside the extracted repository under **SketchArcade**. Choose **Saved games** and start at **7 / 7**. Predict the answer before choosing **Reveal the drawings**.

| Round | Try this |
|---|---|
| 7. Cat and clock | Catch the star. Can the clock fool you? |
| 2. The riddle | What could have one more side than a triangle? |
| 3. Reverse the roles | Which shape can roll? What changes when you chase it? |
| 4. Switch to Nepali | Compare the drawings with round 3. Did the title change? |
| 5. The surprise | Open **Can Gemma recognize its own drawings?** Which part of the game would you check first? |

Select **Play saved game**, then **Play now**. Move with the arrow keys or drag. Catch three green objects. Three hits from red objects end the round. Use **Saved games** to return. Choose a round from the menu to switch examples.

The seven examples are selected local recordings. The separate picture check shows a fifth recorded request to the same model. It saw an unlabeled picture with a question and no game prompt. The check leaves the game unchanged. You can inspect the original prompts and replies under [samples/showcase](samples/showcase/).

## Try your own idea locally

Use Python 3.9 or newer from the repository root. On Windows replace `python3` with `py -3`. Start Ollama with `gemma4:e2b-it-q4_K_M` installed. If you want to run the model, [install Ollama](https://ollama.com/download) and run `ollama pull gemma4:e2b-it-q4_K_M`. The download is about 4.6 GB. No pip packages or API key are required.

```sh
python3 -m SketchArcade.server
```

Open [the studio](http://127.0.0.1:8792/) in a browser. For a different Ollama port set `OLLAMA_PORT` before starting Python. The default is 11434.

* Choose **Draw with Gemma** and type a premise. A short, concrete description tends to work well. You can also record up to 12 seconds of audio with microphone permission.
* For the workshop prompts, open **Saved games** and choose **Edit prompt for a live run**. **Draw and play** replaces the three studio drawings. Results can vary. The Nepali examples used typed text.
* To make your own rules, draw on the three cards and press **Record**. Say who you are, what to catch, what to dodge and a target from 1 to 9. **Build my game** sends the sheet and audio in one request. Check the roles before playing.

Live mode sends the relevant input to the Python server on this computer and then to local Ollama. The app keeps your drawings and recordings in memory. Reloading clears them. Use **Recorded replay** if the model is unavailable.

## Inspect or rebuild

Run these commands from the repository root. The tests and scoring work offline. The last command regenerates the standalone HTML from the samples and source.

```sh
python3 -m unittest SketchArcade.test_arcade
python3 -m SketchArcade.score
python3 -m SketchArcade.server --offline
```

The score compares two versions of the separate voice game using seven synthetic English notes and six orders of the same three sketches. It measures the assigned roles and goal. The seven saved idea games are outside that comparison.
