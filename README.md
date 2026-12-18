# Building AI Agents When Every Cent Counts

Niural AI Labs · DevFest Nepal 2026 · Kathmandu

[**Play the demos**](https://dhiraj-niural.github.io/devfest-nepal-2026/) · [Download for offline use](https://github.com/dhiraj-niural/devfest-nepal-2026/archive/refs/heads/main.zip)

How often does your agent get the whole task right? When it misses, can you fix the result without another model call?

| Try it | What to check |
|---|---|
| [Sketch Arcade](https://dhiraj-niural.github.io/devfest-nepal-2026/#arcade) | Play as a cat. Catch the star and dodge the clock. Can Gemma recognize its own drawings? |
| [Packet Race](https://dhiraj-niural.github.io/devfest-nepal-2026/#race) | Listen to the update. Pick a route. Check whether five matching answers can all be wrong. |
| [Receipt](https://dhiraj-niural.github.io/devfest-nepal-2026/#receipt) | Watch the total disappear. Can you restore it from the first response? |

**Offline** · Extract the ZIP and open **docs/index.html**. The site includes recorded Gemma responses and runs the games in your browser. It needs no account, Python, model download or internet connection. The receipt and booking are simulations. Nothing is submitted.

If the microphone or model is unavailable, open [Voice studio](https://dhiraj-niural.github.io/devfest-nepal-2026/#studio) or select it from the chapter menu. Click **Replay voice** once to hear a synthetic request for an underwater diner and watch the recorded game take shape.

## Live

Google [released Gemma 4 on 2 April 2026](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/) with open weights under Apache 2.0. E2B can take text, speech and pictures on one laptop. To try your own voice or prompt, use Python 3.9+ and [Ollama](https://ollama.com/download). Start Ollama and open a terminal in the extracted folder containing this README.

```sh
ollama pull gemma4:e2b-it-q4_K_M
python3 -m Stage.show --serve
```

Skip the first command if you already have this model. On Windows replace `python3` with `py -3`. Open [the local show](http://127.0.0.1:8793/) in a separate tab. Only the local version uses your microphone or sends requests to Ollama. Press Ctrl+C in the terminal to stop the server.

The model download is about 4.6 GB. We tested on a 48 GB Mac. Memory needs and speed vary. [Setup checks and source](Stage/README.md)

## Check the results

A human checked two maps. On 80 recorded E2B attempts, [Python ranking](PacketRace/rules.py) improved whole-task accuracy from **35/80 to 65/80** using the same responses. Ten tool calls were unusable and five closure reports were wrong. [See the inputs, scoring rules and limits](PacketRace/audit/plan.md).

[Run the checks](ENGINEERS.md) · [Sketch Arcade studio](SketchArcade/README.md) · [Optional Packet Race exercise](PacketRace/README.md)
