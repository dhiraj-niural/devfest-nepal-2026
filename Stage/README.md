# Run the show

[Setup from the repository root](../README.md) starts one local server on `127.0.0.1:8793`. It serves [the same page](../docs/index.html) as the recording-only site, with microphone access and same-origin requests enabled. Everything needed for replay is embedded in that file.

## When the live option is missing

1. Check `ollama list` for `gemma4:e2b-it-q4_K_M`. Make sure Ollama is running locally. The server expects port 11434. Set the `OLLAMA_PORT` environment variable before starting Python for another local port.
2. Open [the local status endpoint](http://127.0.0.1:8793/status). A true `live` value means Ollama listed that tag. Reload [the local show](http://127.0.0.1:8793/) and try a short typed idea to confirm inference.
3. To speak, allow microphone access in the [local voice studio](http://127.0.0.1:8793/#studio). Click **Replay voice** to play the synthetic underwater diner example without a microphone or a model. Live outputs can differ from recorded ones. Audio support depends on the installed runtime.

Keep both services on loopback. The hosted version never needs access to your Ollama port. Only the local tab sends inputs to the local server.

## Find the code

| File | Responsibility |
|---|---|
| [show.py](show.py) | Assemble the page, serve on loopback and route requests to the model. |
| [show.js](show.js) | Move between demos, show the race and compare groups of attempts. |
| [Sketch Arcade](../SketchArcade/) | Validate model-generated drawing paths and run the browser game. |
| [Packet Race audit](../PacketRace/audit/) | Collect and score route proposals using the original picture and voice update. |
| [receipt/model.py](receipt/model.py) and [receipt/app.js](receipt/app.js) | Validate the proposed form fields. Drop the first total, then check and repair the draft. |
| [booking.py](booking.py) | Simulate an acknowledged save that never reaches the agenda. Test verification, reuse and filtering. |

## Rebuild after editing

Only rebuilding needs Pillow for the board thumbnails. Use a virtual environment from the repository root. On Windows use `.venv\Scripts\activate` to activate it.

```sh
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install Pillow
python3 -m Stage.show
python3 -m unittest Stage.test_show
```

Publish only **docs/** for a static site. The build blocks browser requests and microphone use in embedded demos. The local server restores these capabilities in memory and leaves the file unchanged. See [the checks](../ENGINEERS.md) before distributing a new build.

Inter is distributed under the [SIL Open Font License](../PacketRace/assets/Inter-LICENSE.txt). The bundled audio uses synthetic speech. The receipt and sample schedule are fictional. No model weights are included.
