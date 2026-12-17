# Receipt to draft

Can a small vision model fill an expense form when a field silently drops its value? This optional Niural AI Labs demo uses one synthetic café receipt. It runs locally and never submits an expense.

## Run it

From the lab root, run `python3 receipt/server.py` (Windows `py -3 receipt/server.py`). Open [127.0.0.1:8790](http://127.0.0.1:8790). Use this exact address. Stop the server with Ctrl+C. Requires Python 3.9+ and a browser.

- **Replay** works without Ollama. Select Replay and click **Replay** in the command bar. The image, model, prompt, tool schema and settings must match the capture. The model time and tokens come from that earlier run.
- **Live** uses Ollama and `gemma4:e2b-it-q4_K_M` on the same machine. Follow the [model setup](../README.md#before-the-workshop). Set `OLLAMA_PORT` before starting the server if your local port differs from 11434. Type a request or leave the default command in place and press Enter. A failed call stops the run. Select Replay manually if needed.

## Watch the total

1. The server sends the PNG and one tool definition to the model. Gemma supplies the arguments for a single native `fill_expense` call. The browser executes that tool against its own form. The moving pointer illustrates the browser code. The highlights use fixed positions on this sample image.
2. All four writes return “accepted.” The demo deliberately skips the first total write. Read-back finds the blank field.
3. The browser reuses the same arguments to retry only the missing field, then reads the form again. A second mismatch stops the run.
4. Compare the draft with the receipt yourself. Expect RIDGE CAFE, 2026-12-18 and NPR 750.00. **4 / 4 match** checks the form against the tool arguments. A model can still misread the receipt. Edit any field to try correcting it. Running again, switching modes or refreshing clears edits.

Expand **Inspect tool call and field checks** for the raw arguments, token counts, acknowledgements and both reads. **Model request** measures the local Ollama round trip. The time beside **Total restored** or **Ready for review** measures the current browser run including the visible field transitions and pause for the dropped total. First loads can be slower. A warm repeat of this fixed image may benefit from caching.

## Try a change

Turn off **Drop first total** and run again. Inspect the trace in both cases. Which check tells you no retry is necessary?

Run `python3 receipt/check.py` from the lab root for five offline tests of the model request and replay contract. To check the browser, run Replay and look for exactly one retry and two reads in the trace.
