"""Rescore one fixed budget with your function. No model or Internet needed."""
from audit.score import load, stats, parse
from challenge import choose


def main():
    attempts = [t for t in load("E2B") if t["arm"]=="together" and t["rep"]]
    for title, rule in [("Gemma", None), ("Your code", choose)]:
        row = stats(attempts,rule)
        print(f"{title:10} {row['hits']}/80 decisions correct   "
              f"{row['perfect']}/16 cases right all five times")
    print("Same 80 saved calls. No new inference. Your function gets a reviewed map.")
    print("Each decision needs the exact closures AND the right winner.")
    print("Five runs per update on the first board")
    for n in [0,4]:
        trials=[t for t in attempts if t["board"]==0 and t["note"]==n]
        from audit.score import NOTES, decision
        print(NOTES[n][0])
        for t in trials:
            raw=parse(t)
            print("  Rejected" if raw is None else
                  f"  Closed {list(raw[0])}   Gemma {raw[1]}   Your code {decision(t,choose)[1]}")


if __name__=="__main__":
    main()
