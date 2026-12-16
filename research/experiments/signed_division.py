"""Replay the three signed division contracts, using exact rational oracles."""
import json
from fractions import Fraction
from math import ceil, floor, trunc
from pathlib import Path
from sys import argv


def divide(n, d, mode):
    if d == 0:
        raise ZeroDivisionError("zero denominator")
    magnitude, remainder = divmod(abs(n), abs(d))
    q = -magnitude if (n < 0) != (d < 0) else magnitude
    if mode == "floor":
        if remainder and (n < 0) != (d < 0):
            q -= 1
    elif mode == "euclidean":
        if remainder and n < 0:
            q += 1 if d < 0 else -1
    elif mode != "trunc":
        raise ValueError("unknown signed division mode")
    return q, n - d*q


def check(condition, message):
    if not condition:
        raise ValueError(message)


def replay(inputs):
    modes = ("floor", "trunc", "euclidean")
    lo, hi = inputs["numerator_interval"]
    a, b = inputs["denominator_interval"]
    check(lo <= hi and a <= b, "reversed input interval")
    pairs = {(n, d) for n in range(lo, hi+1) for d in range(a, b+1)}
    pairs.update((int(n), int(d)) for n, d in inputs["extra_pairs"])
    exact = unequal = zero_rejections = nonzero = 0
    for n, d in sorted(pairs):
        if d == 0:
            for mode in modes:
                try:
                    divide(n, d, mode)
                except ZeroDivisionError:
                    zero_rejections += 1
                else:
                    raise ValueError(f"{mode} accepted zero divisor for {n}")
            continue
        nonzero += 1
        value = Fraction(n, d)
        q_expected = (floor(value), trunc(value), floor(value) if d > 0 else ceil(value))
        comparisons = []
        for mode, oracle in zip(modes, q_expected):
            q, r = divide(n, d, mode)
            check(q == oracle and d*q + r == n and abs(r) < abs(d),
                  f"{mode} violated quotient or remainder contract at {(n, d)}")
            if r:
                expected_sign = {"floor": d, "trunc": n, "euclidean": 1}[mode]
                check((r > 0) == (expected_sign > 0), f"{mode} has wrong remainder sign")
            comparisons.append((q, r))
        if n % d == 0:
            exact += 1
            check(len(set(comparisons)) == 1 and comparisons[0][1] == 0,
                  "exact division did not recover the same quotient")
        elif len(set(comparisons)) > 1:
            unequal += 1
    for case in inputs["witnesses"]:
        for mode in modes:
            check(divide(case["n"], case["d"], mode) == tuple(case[mode]),
                  f"incorrect explicit witness for {mode}")
    return {"nonzero_pairs": nonzero, "mode_checks": nonzero*3, "exact_pairs": exact,
            "pairs_with_distinct_results": unequal, "zero_rejections": zero_rejections,
            "witnesses": inputs["witnesses"]}


if __name__ == "__main__":
    inputs = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(replay(inputs), sort_keys=True, separators=(",", ":")))
