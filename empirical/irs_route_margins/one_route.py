"""Sharp directional bounds with exact margins and within-state counts."""
import json

from empirical.irs_route_margins import replay


def _counts(values):
    values = tuple(values)
    if len(values) != 3 or any(type(v) is not int or v < 0 for v in values):
        raise ValueError("expected three nonnegative integers")
    return values


def identify(rows, cols, stays, route_bands=()):
    """Bounds with any closed integer bands (origin, destination, low, high).

    All indices are zero-based in the same fixed three-state order.
    Returns None if the inputs have no compatible nonnegative integer table.
    """
    rows, cols, stays = map(_counts, (rows, cols, stays))
    a, b, c = (n - s for n, s in zip(rows, stays))
    u, v, w = (n - s for n, s in zip(cols, stays))
    if a + b + c != u + v + w or min(a, b, c, u, v, w) < 0:
        return None

    # All six counts are affine in x = AB, signs alternating around the cycle.
    terms = {(0, 1): (1, 0), (0, 2): (-1, a),
             (1, 0): (-1, u + v - c), (1, 2): (1, b - u - v + c),
             (2, 0): (1, c - v), (2, 1): (-1, v)}
    lo, hi = max(0, v - c, u + v - b - c), min(a, v, u + v - c)
    for i, j, lower, upper in route_bands:
        if (any(type(n) is not int for n in (i, j, lower, upper))
                or (i, j) not in terms or lower < 0 or upper < lower):
            raise ValueError("invalid directed route or integer band")
        slope, offset = terms[i, j]
        if slope == 1:
            lo, hi = max(lo, lower - offset), min(hi, upper - offset)
        else:
            lo, hi = max(lo, offset - upper), min(hi, offset - lower)
    if lo > hi:
        return None

    def witness(x):
        t = [[0] * 3 for _ in range(3)]
        for i, s in enumerate(stays):
            t[i][i] = s
        for (i, j), (slope, offset) in terms.items():
            t[i][j] = slope * x + offset
        return t

    def score(t):
        return sum(t[i][(i + 1) % 3] - t[(i + 1) % 3][i] for i in range(3))

    low, high = witness(lo), witness(hi)
    return {"ab_interval": [lo, hi], "score_interval": [score(low), score(high)],
            "score_step": 6, "support_size": hi - lo + 1,
            "endpoint_witnesses": [low, high]}


def report():
    prior = replay.report()
    t = prior["matched_returns"]
    rows, cols, stays = prior["origin_totals"], prior["destination_totals"], tuple(t[i][i] for i in range(3))
    ab = t[0][1]
    return {
        "source": replay.SOURCE, "observed_ab": ab, "order": prior["order"],
        "observed_score": prior["observed_directional_difference"],
        "exact_margins_and_same_state_counts": identify(rows, cols, stays),
        "plus_one_exact_directed_count": identify(rows, cols, stays, [(0, 1, ab, ab)]),
        "plus_simulated_count_error": {
            str(e): identify(rows, cols, stays, [(0, 1, ab - e, ab + e)])
            for e in (461, 462)},
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True))
