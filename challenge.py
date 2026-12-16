"""Edit save_verified, then run python3 challenge.py. No model required."""


def save_verified(session_id, save, read_agenda):
    # TODO: read back after each save. Allow at most two saves.
    return save(session_id) == "accepted"


def check(implementation):
    passed = True
    for loss, goal, expected_calls in [("none", True, 1), ("once", True, 2), ("always", False, 2)]:
        agenda = {"B2"}  # A nonempty agenda alone does not prove F6 was saved.
        calls, reads = [], []

        def save(session_id):
            calls.append(session_id)
            if len(calls) > 2:
                raise RuntimeError("Stop after two saves.")
            if loss == "none" or (loss == "once" and len(calls) == 2):
                agenda.add(session_id)
            return "accepted"

        def read_agenda():
            reads.append(len(calls))
            return set(agenda)

        result = implementation("F6", save, read_agenda)
        ok = (result is goal and calls == ["F6"] * expected_calls
              and reads == list(range(1, expected_calls + 1))
              and ("F6" in agenda) == goal)
        passed &= ok
        print(f"  loss = {loss:7}    saves = {len(calls)}    reads = {len(reads)}    "
              f"returned {str(result):5}    {'PASS' if ok else 'FAIL'}")
    return passed


if __name__ == "__main__":
    raise SystemExit(0 if check(save_verified) else 1)
