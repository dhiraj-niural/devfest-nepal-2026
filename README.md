# Building AI Agents When Every Cent Counts

Niural AI Labs at DevFest Nepal 2026, Kathmandu

Can you fix a wrong decision without another model call? You’ll test one Python function against 80 saved decisions from Gemma 4 E2B.

## Start here

[Download the workshop ZIP](https://github.com/dhiraj-niural/devfest-nepal-2026/archive/refs/heads/main.zip). Extract it once. Open **PacketRace** in your editor. Bring Python 3.9 or newer. The exercise works offline with the standard library. You can leave Ollama and the model download for later.

Open a terminal in **PacketRace**. You should see both `challenge.py` and `reliability.py`. Run the commands separately, even when the first one reports failures.

```sh
python3 challenge.py
python3 reliability.py
```

On Windows use `py -3` in place of `python3`. **2 of 5 passed** and **35/80 decisions correct** are the intended starting results. The first command exits with code 1 while any test still fails.

### The 25-minute pair exercise

Follow the [pair instructions](PacketRace/README.md). Edit only `choose` in **PacketRace/challenge.py**. Decide which routes are open and add both delays. Swap keyboards to handle the case where every route closes. Run both commands again. Which errors can your code fix?

**No Python available?** Open **PacketRace/Packet Race.html** in a browser, choose **Optimize** and vote before revealing the other attempts. This replay shows the reference solution. Only the terminal scores your edits.

### Replay the opening after the exercise

Open **SketchArcade/Sketch Arcade.html** and select **Saved games**. Try rounds **2–5** to see how the shapes change roles, what happens with a typed Nepali prompt and whether Gemma recognizes its own drawings. The [optional live studio](SketchArcade/README.md) can draw a new game on your laptop.

[Helping in the room](ENGINEERS.md) · [Earlier booking and receipt exercises](https://github.com/dhiraj-niural/devfest-nepal-2026/tree/ace85d38c2f8cafdbf3c12b6e476b120e2c405ef)
