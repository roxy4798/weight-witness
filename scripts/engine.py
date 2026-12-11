"""Exact minimization on an integer box-constrained weight simplex."""
import re

SCALE = 10_000
ID = re.compile(r"[a-z][a-z0-9_-]{0,47}")


def keyed(mapping, minimum, maximum, label):
    if not isinstance(mapping, dict) or not minimum <= len(mapping) <= maximum:
        raise ValueError(f"{label} must contain {minimum}..{maximum} entries")
    if any(not ID.fullmatch(key) for key in mapping):
        raise ValueError(f"{label} keys must be short lowercase identifiers")


def points(value):
    if type(value) is not int or not 0 <= value <= SCALE:
        raise ValueError("scores and weights must be integers in 0..10000")
    return value


def minimum_margin(scores, rival, bounds):
    difference = {key: scores[key] - rival[key] for key in bounds}
    weights = {key: bound[0] for key, bound in bounds.items()}
    remaining = SCALE - sum(weights.values())
    for key in sorted(bounds, key=lambda k: (difference[k], k)):
        increase = min(remaining, bounds[key][1] - weights[key])
        weights[key] += increase
        remaining -= increase
        if remaining == 0:
            break
    margin = sum(weights[key] * difference[key] for key in weights)
    return margin, weights


def analyze(data):
    if not isinstance(data, dict) or set(data) != {"weight_bounds", "scores"}:
        raise ValueError("expected weight_bounds and scores")
    bounds, scores = data["weight_bounds"], data["scores"]
    keyed(bounds, 1, 32, "weight_bounds")
    keyed(scores, 2, 32, "scores")
    for bound in bounds.values():
        if not isinstance(bound, list) or len(bound) != 2 or points(bound[0]) > points(bound[1]):
            raise ValueError("each weight bound must be [lower, upper] with lower <= upper")
    if sum(b[0] for b in bounds.values()) > SCALE or sum(b[1] for b in bounds.values()) < SCALE:
        raise ValueError("weight bounds cannot sum to 10000")
    for row in scores.values():
        if not isinstance(row, dict) or row.keys() != bounds.keys():
            raise ValueError("each score row must cover exactly the criteria in weight_bounds")
        for value in row.values():
            points(value)
    alternatives = {}
    comparisons = []
    for name in sorted(scores):
        margins = []
        for rival in sorted(scores.keys() - {name}):
            margin, witness = minimum_margin(scores[name], scores[rival], bounds)
            margins.append(margin)
            comparisons.append({"alternative": name, "rival": rival,
                                "minimum_margin": margin, "witness_weights": witness})
        worst = min(margins)
        status = "strict_winner" if worst > 0 else "guaranteed_co_winner" if worst == 0 else "can_lose"
        alternatives[name] = {"status": status, "worst_margin": worst}
    return {"margin_denominator": SCALE ** 2, "alternatives": alternatives,
            "comparisons": comparisons}
