# Packet Race

**Can you fix a wrong decision without another model call?**

A voice message says which routes are closed. A picture shows two delays for each route. Gemma proposes a route. Your program gets a reviewed copy of the map. You decide which parts of the proposal to trust.

## Start here

From the extracted workshop, open the **PacketRace** folder. Open **Packet Race.html** and select **Optimize**. Play the voice note. Vote before revealing the four extra attempts. Stop there until your pair has tried the fix.

Open a terminal in this folder. Use Python 3.9 or newer. On Windows use `py -3` in place of `python3`. No package installation, account, network or model download is needed.

```sh
python3 challenge.py
python3 reliability.py
```

Expect **2/5** and **35/80**. The first command intentionally fails. The five software tests check five different situations. The second command scores recorded model responses on 16 cases with five attempts per case.

## Pair exercise · 25 minutes

1. **First five minutes.** Take turns adding the left and right delays on each open path. Which mistake can code catch? Open `challenge.py` and find `choose`. It currently returns Gemma’s pick unchanged.
2. **Next ten minutes.** Edit only `choose`. Ignore closed routes and select the open path with the smallest sum. Work from the rows you receive. For now, use the prediction when no path remains. Save and run `python3 challenge.py` again. Expect 4/5.
3. **Next five minutes.** Swap keyboards. If every route is down, return the string `'None'`. Run both commands again. Aim for 5/5 software tests. See how often your function now gets the whole decision right.
4. **Last five minutes.** Find the update that says only Park works. What did the model report as closed? Can arithmetic alone fix it? Tell your partner where you would stop and request confirmation.

No Python today? Work with a partner or finish **Optimize** in the browser. **Build it** steps 4–6 show the reference changes. The browser replay uses the reference solution. The terminal scores your code.

## How to read the scores

Each recorded update needs a valid tool call, exactly the right closures and the fastest open path. The model saw an image, a prompt and a WAV. The Python rule gets the map that a human checked once. The correct closure list and winner are used only for grading. No real packet is sent.

**pass@k** counts groups of k attempts with at least one success. **pass^k** counts groups with all k correct. The browser lets you change k. The Pareto frontier highlights designs where improving one measure requires giving up another among the measured options, or where a single design already does best on both.

[Optional exercises, live setup and credits](Extensions.md) · [Measurement protocol](audit/plan.md)

Run `python3 audit/score.py` to check the results offline. The two JSONL files contain individual recorded responses, settings and timing. The full exercise uses synthetic English speech and two diagrams. The original three race clips are separate teaching examples.
