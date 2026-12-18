# Reviewing the DevFest workshop

Start with README.md and ENGINEERS.md. The main entry is docs/index.html. From the repository root run `python3 -m unittest Stage.test_show` and follow the replay checks. Regenerate the static site from Stage using the build instructions in Stage/README.md when its source changes. Work offline in a clean extracted download. All commands use Python 3.9+ with the standard library. On Windows replace python3 with py -3.

Inside PacketRace run `python3 -m unittest` (24 tests), then run `python3 challenge.py` (2/5, intentional exit 1) and `python3 reliability.py` (35/80) separately. Keep the starter in challenge.py and build.py unchanged during review. Check edits in a scratch copy. Only the terminal evaluates a participant’s edits. Open Packet Race.html and choose Optimize for recorded playback.

From the repository root run `python3 -m unittest SketchArcade.test_arcade` (15 tests). Open SketchArcade/Sketch Arcade.html and select Saved games. Try round 7 and rounds 2–5. See SketchArcade/README.md for optional live inference. Never download models as part of the offline test. Keep collected responses separate from the supplied captures.

Report the platform, Python version, whether tests ran live or offline, actual scores and the first step that failed. Flag untested hardware.
