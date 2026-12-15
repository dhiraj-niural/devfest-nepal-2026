"""Compare recorded task-1 usage with example prices. All amounts are illustrative."""
from lab import run

# Example US dollars per million tokens, not an actual vendor quote.
INPUT, OUTPUT = 1, 4

for name, slim in [("Verify only", False), ("All controls", True)]:
    result = run(0, slim, True, slim, "replay", restrict=slim)
    assert result["success"]
    inputs = sum(c["inputs"] for c in result["calls"])
    outputs = sum(c["outputs"] for c in result["calls"])
    price = (inputs * INPUT + outputs * OUTPUT) / 1_000_000
    print(f"\n  {name}   /   Task 1   /   recorded usage")
    print(f"  Input {inputs:>6}     Output {outputs:>4}")
    print(f"  Example price per 1,000 completed bookings    USD {price * 1000:.3f}")
print("\n  Assumed USD 1 per million input and USD 4 per million output tokens.")
print("  Model inference only. Actual local API fees were zero.\n")
