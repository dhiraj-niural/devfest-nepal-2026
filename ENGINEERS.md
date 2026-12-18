# Helping a pair get started

Use a fresh copy of the [workshop ZIP](https://github.com/dhiraj-niural/devfest-nepal-2026/archive/refs/heads/main.zip). Extract it once and open a terminal in **PacketRace**. Participants only need Python 3.9 or newer. If someone opens a booking exercise, they have the earlier download.

| Time | What to check |
|---|---|
| 0–9 min | Dhiraj shows saved Sketch Arcade rounds 2–5 and the route vote. Help pairs find PacketRace. No model installation is needed. |
| 9–14 min | Run `python3 challenge.py` and then `python3 reliability.py`. The starter gives 2/5 and 35/80. The first command deliberately exits with code 1. |
| 14–24 min | Edit only `choose`. Exclude closed routes and add both delays. Keeping the prediction if no route remains gives 4/5 and 60/80. |
| 24–29 min | Swap keyboards. Return the string `'None'` when every route is closed. Check 5/5 and 65/80 on the same responses. |
| 29–34 min | Find the note where only Park works. Ask why a correct sum still gives the wrong route. |
| 34–45 min | Compare results with the room. Save setup questions for after the discussion. |

## If someone gets stuck

- On Windows, use `py -3 challenge.py` followed by `py -3 reliability.py`. Check the folder contains both files. Run each command separately.
- Without Python, open **PacketRace/Packet Race.html** and select **Optimize**. Browser replay shows the reference solution. Check personal edits in the terminal.
- To rehearse the opening, open **SketchArcade/Sketch Arcade.html**, choose **Saved games** and start at round 2. In round 5 expand the picture question after a vote. That fifth request ran separately from the four used to build the game.
- For a rehearsal check, try an unfamiliar laptop and record the OS, Python version, starting scores and any confusing steps. No minimum RAM for local inference has been verified.
