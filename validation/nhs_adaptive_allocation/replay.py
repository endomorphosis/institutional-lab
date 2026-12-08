"""Finite conditional transfer allocation under synthetic response worlds."""
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PRIOR = ROOT / "empirical" / "nhs_transfer_funnel" / "report.json"
PRIOR_SHA = "61df7d483d0328f73dacd36a1a5506f2159ac6ce2a692b570ec32d403dda4925"
REPORT = Path(__file__).with_name("report.json")
MODES = ("finite", "iid")
BUDGETS = (1, 2, 4, 8)
SCENARIOS = {f"uncertain_{q.numerator}_{q.denominator}": ((q, (18, 30)), (1-q, (3, 120)))
             for q in (F(1, 4), F(1, 2), F(3, 4))}
SCENARIOS["known_equal"] = ((F(1), (9, 60)),)


def likelihood(n, k, d, s, finite):
    if finite:
        return F(comb(k, s) * comb(n-k, d-s), comb(n, d))
    p = F(k, n)
    return p**s * (1-p)**(d-s)


def update(state, pool, ok):
    d0, s0, d1, s1 = state
    return (d0+1, s0+ok, d1, s1) if pool == 0 else (d0, s0, d1+1, s1+ok)


def solve(sizes, mixture, mode, budget):
    if mode not in MODES or type(budget) is not int or not 1 <= budget <= min(sizes):
        raise ValueError("invalid mode or common action budget")
    if len(sizes) != 2 or any(len(responders) != 2 or not 0 <= w <= 1 or
       any(not 0 <= k <= n for k, n in zip(responders, sizes, strict=True))
       for w, responders in mixture) or sum(w for w, _ in mixture) != 1:
        raise ValueError("invalid prior")
    finite = mode == "finite"
    rate = [sum(w * F(k[i], sizes[i]) for w, k in mixture) for i in range(2)]
    fixed, split = max((x*rate[0] + (budget-x)*rate[1], x) for x in range(budget+1))

    @lru_cache(maxsize=None)
    def value(state):
        draws = (state[0], state[2])
        yes = (state[1], state[3])
        if sum(draws) == budget:
            return F(0), None
        mass = [w * likelihood(sizes[0], k[0], draws[0], yes[0], finite) *
                    likelihood(sizes[1], k[1], draws[1], yes[1], finite)
                for w, k in mixture]
        den = sum(mass)
        if not den:
            return F(0), None
        values = []
        for i in range(2):
            numerator = F(0)
            for a, (_, k) in zip(mass, mixture, strict=True):
                if a:
                    numerator += a * (F(k[i]-yes[i], sizes[i]-draws[i])
                                      if finite else F(k[i], sizes[i]))
            hit = numerator / den
            v = F(0)
            if hit:
                v += hit * (1 + value(update(state, i, 1))[0])
            if hit < 1:
                v += (1-hit) * value(update(state, i, 0))[0]
            values.append(v)
        first = int(values[1] > values[0])
        return values[first], first

    init = (0, 0, 0, 0)
    optimum, first = value(init)
    if optimum < fixed:
        raise AssertionError("adaptive policy cannot underperform its static subset")
    next_on = {label: (value(update(init, first, ok))[1] if budget > 1 else None)
               for label, ok in (("after_success", 1), ("after_failure", 0))}
    return dict(static=str(fixed), static_pool0=split, adaptive=str(optimum),
                gain=str(optimum-fixed), first=first, **next_on)


def replay(path=PRIOR):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != PRIOR_SHA:
        raise ValueError("prior NHS funnel report SHA256 mismatch")
    obs = json.loads(raw)["observed"]
    sizes = (obs["capacity_identified"]-obs["accepted"],
             obs["requests"]-obs["capacity_identified"])
    return dict(sizes=list(sizes), observed_acceptances=obs["accepted"],
                rows=[dict(mode=mode, scenario=name, budget=b,
                           **solve(sizes, SCENARIOS[name], mode, b))
                      for mode, name, b in product(MODES, SCENARIOS, BUDGETS)])


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
