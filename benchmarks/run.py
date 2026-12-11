"""Check every reported minimum against an independent finite enumeration."""
import itertools
import json
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from engine import analyze


def evaluate():
    rng = random.Random(7281)
    passed = baseline = total = 0
    for case in range(100):
        # A narrow simplex makes exhaustive enumeration inexpensive. Wide score
        # gaps would rarely flip rankings, so center the last score at a near tie.
        room = rng.randint(2, 14)
        floor = [3000, 3000, 4000 - room]
        limits = [rng.randint(1, room), rng.randint(1, room), room]
        keys = ["a", "b", "c"]
        bounds = {k: [lo, lo + gap] for k, lo, gap in zip(keys, floor, limits)}
        left = [rng.randint(1000, 9000), rng.randint(1000, 9000)]
        last = round(5000 - sum((s - 5000) * n for s, n in zip(left, floor)) / floor[2])
        left.append(max(0, min(10000, last + rng.randint(-3, 3))))
        rows = {"left": dict(zip(keys, left)), "right": dict.fromkeys(keys, 5000)}
        receipt = analyze({"weight_bounds": bounds, "scores": rows})
        weights = [tuple(lo + v for lo, v in zip(floor, extra))
                   for extra in itertools.product(*(range(cap + 1) for cap in limits))
                   if sum(extra) == room]
        margins = [sum((v - 5000) * n for v, n in zip(left, points)) for points in weights]
        for index, sign in enumerate([1, -1]):
            pair = receipt["comparisons"][index]
            witness = list(pair["witness_weights"][k] for k in keys)
            exact = min(sign * m for m in margins)
            passed += (pair["minimum_margin"] == exact and tuple(witness) in weights
                       and sign * sum((s - 5000) * n for s, n in zip(left, witness)) == exact)
            # A single feasible setting is a common shortcut for rank stability.
            baseline += (sign * margins[len(margins) // 2] > 0) == (exact > 0)
            total += 1
    return {"ordered_pairs": total, "verified_minima_and_witnesses": passed,
            "single_setting_strict_sign_correct": baseline}


if __name__ == "__main__":
    result = evaluate()
    print(json.dumps(result, sort_keys=True))
    sys.exit(0 if result["verified_minima_and_witnesses"] == result["ordered_pairs"] else 1)
