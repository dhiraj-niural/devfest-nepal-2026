# Check a demo download

Start from a clean extracted ZIP. Open **docs/index.html** directly. Disconnecting from the internet is optional. No model is required.

1. In Sketch Arcade, watch Gemma’s saved **Cat and clock** drawings appear. Play the game. Check movement with the arrow keys or a drag. Open **Voice studio** and click **Replay voice** once. Check that the synthetic diner request plays and a new game appears.
2. In Packet Race, choose the first map and message. Listen and vote. Reveal five recorded attempts. They all pick River. Hill takes 9 ms and wins.
3. In Receipt, keep the dropped total enabled. Restore the missing value. Look for NPR 750.00 and one recorded call.
4. In the bonus booking demo, choose the accessible forms workshop. Check the saved session against the request. Restricting the eligible IDs allows the recorded agent to save C3.
5. In the retry comparison, pick one missed closure and k = 2. At least one attempt succeeds in 10 of 10 pairs. Both succeed in 6 of 10 pairs. This example uses separate transcription and decision calls.

## Automated offline checks

Use Python 3.9+ with the standard library. On Windows use `py -3` for `python3`. The server tests open a temporary loopback port. No test requires a model or internet access.

```sh
python3 -m unittest Stage.test_show SketchArcade.test_arcade
cd PacketRace
python3 -m unittest
python3 audit/score.py
```

In **PacketRace**, check the optional exercise separately. Run `python3 challenge.py` for 2/5 and an intentional exit code of 1. Then run `python3 reliability.py` for 35/80. The browser uses the reference implementation. The terminal scores your edits.

## Optional live check

Follow [local setup](README.md). Try a typed idea, a voice note with permission, a live route, a booking and an expense draft. If a request fails, return to the recorded action without restarting. Report OS, browser, Python, model tag, runtime version, memory and the first failed step. Separate recorded outcomes from live results. Avoid recording or sharing personal prompts or voice samples.
