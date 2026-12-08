"""One-choice-delayed transfer feedback, with exact finite or IID draws."""
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path

from validation.nhs_adaptive_allocation.replay import MODES, SCENARIOS, likelihood, update

REPORT = Path(__file__).with_name("report.json")
PRIOR = Path(__file__).parents[1] / "nhs_adaptive_allocation" / "report.json"
PRIOR_SHA = "99844120ae78721c2518379210ebb4e6d8addaead4ca56fd7ad027503b53cd81"


def solve(sizes, mixture, mode, budget):
    if (mode not in MODES or len(sizes) != 2 or type(budget) is not int
            or not 1 <= budget <= min(sizes)):
        raise ValueError("invalid mode, sizes or common action budget")
    finite = mode == "finite"

    @lru_cache(maxsize=None)
    def hit(state, i):
        d, s = state[::2], state[1::2]
        weighted = [(w * likelihood(sizes[0], k[0], d[0], s[0], finite)
                     * likelihood(sizes[1], k[1], d[1], s[1], finite), k)
                    for w, k in mixture]
        return sum(m * (F(k[i]-s[i], sizes[i]-d[i]) if finite else F(k[i], sizes[i]))
                   for m, k in weighted if m) / sum(m for m, _ in weighted)

    @lru_cache(maxsize=None)
    def best(state, pending, remaining):
        if not remaining:
            return (F(0) if pending is None else hit(state, pending)), None
        if pending is None:
            action_values = [best(state, i, remaining-1)[0] for i in range(2)]
        else:
            p = hit(state, pending)
            # Both continuations use the *same* newly committed pool.
            action_values = [sum(w * (ok + best(update(state, pending, ok), i, remaining-1)[0])
                                 for ok, w in enumerate((1-p, p)) if w)
                             for i in range(2)]
        first = int(action_values[1] > action_values[0])
        return action_values[first], first

    return best((0, 0, 0, 0), None, budget)


def replay(path=PRIOR):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != PRIOR_SHA:
        raise ValueError("Run482 report SHA256 mismatch")
    prior = json.loads(raw)
    sizes = tuple(prior["sizes"])
    results = []
    for row in prior["rows"]:
        mode, name, budget = (row[k] for k in ("mode", "scenario", "budget"))
        delayed, first = solve(sizes, SCENARIOS[name], mode, budget)
        static, immediate = (F(row[k]) for k in ("static", "adaptive"))
        if not static <= delayed <= immediate:
            raise AssertionError("policy classes must be nested")
        results.append(dict(mode=mode, scenario=name, budget=budget, static=str(static),
                            immediate=str(immediate), delayed=str(delayed), first=first,
                            retained_gain=str(delayed-static), delay_loss=str(immediate-delayed)))
    return dict(sizes=list(sizes), rows=results)


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
