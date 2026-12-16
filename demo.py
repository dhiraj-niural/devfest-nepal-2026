"""Run one workshop experiment or compare the same three tasks across stages."""
import argparse
from statistics import median
from lab import CASES, MODEL, run

STAGES = {
    "baseline": {},
    "verify": dict(verify=True),
    "trim": dict(verify=True, compact=True),
    "reuse": dict(verify=True, compact=True, reuse=True),
    "limit": dict(verify=True, compact=True, reuse=True, restrict=True),
}


def experiment(task, stage, mode, fault):
    result = run(task - 1, mode=mode, fault=fault, **STAGES[stage])
    print(f"\n  {MODEL}    {mode.upper()}    {stage.upper()}    loss = {fault}")
    print("  " + result["task"] + "\n")
    for line in result["trace"]:
        print("    " + " ".join(line.split()))
    print(f"\n  Agenda   {', '.join(result['agenda']) or 'empty':10}   Expected  {result['expected']}")
    print(f"  Calls    {len(result['calls'])}            Tools     {result['tools']}")
    print(f"  Tokens   {result['tokens']:<10}   Seconds   {result['seconds']:.3f}")
    print("  Goal     " + ("PASS" if result["success"] else "FAIL"))


def compare(repeats, mode, fault):
    print(f"\n  {MODEL}    {mode.upper()}    loss = {fault}")
    print(f"  {len(CASES)} tasks x {repeats} runs per stage    (input + output tokens)\n")
    print("  Stage        Passed     Tokens    Calls   Tools   Median model time")
    for stage, flags in STAGES.items():
        rows = [run(i, mode=mode, fault=fault, **flags)
                for _ in range(repeats) for i in range(len(CASES))]
        passed = sum(r["success"] for r in rows)
        tokens = sum(r["tokens"] for r in rows)
        calls = sum(len(r["calls"]) for r in rows)
        tools = sum(r["tools"] for r in rows)
        seconds = median(r["seconds"] for r in rows)
        print(f"  {stage:<10}  {passed:2}/{len(rows):<3}    {tokens:6,}     {calls:3}     {tools:3}      {seconds:.3f} s", flush=True)
    print("\n  Each stage includes the previous controls. Timing includes model load.")
    print("  Replay uses recorded calls. Repeats use the same three requests.")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=[*STAGES, "compare"])
    p.add_argument("--task", type=int, choices=range(1, len(CASES)+1), default=1)
    p.add_argument("--repeat", type=int, choices=range(1, 11), default=1)
    p.add_argument("--fault", choices=["none", "once", "always"], default="once")
    p.add_argument("--replay", action="store_true")
    a = p.parse_args()
    mode = "replay" if a.replay else "live"
    try:
        if a.stage == "compare":
            compare(a.repeat, mode, a.fault)
        else:
            experiment(a.task, a.stage, mode, a.fault)
    except (RuntimeError, ValueError) as exc:
        raise SystemExit(str(exc))
