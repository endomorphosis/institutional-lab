"""Sharp fiscal-loss bounds over heterogeneous paired home/work departures."""

from dataclasses import asdict, dataclass, replace
import json


TAGS = ("neither", "home", "work", "both")
INCREMENTS = dict(neither=(0, 0, 0), home=(1, 0, 0), work=(0, 1, 0), both=(1, 1, 1))


@dataclass(frozen=True)
class Person:
    key: str
    residence: int
    workplace: int
    credit: int = 0
    allowed: tuple[str, ...] = TAGS

    def __post_init__(self):
        if type(self.key) is not str or not 1 <= len(self.key) <= 64:
            raise ValueError("Require a bounded nonempty person ID")
        if any(type(v) is not int or not 0 <= v <= 10**12
               for v in (self.residence, self.workplace, self.credit)):
            raise ValueError("Require bounded nonnegative integer receipts and credit")
        if self.credit > min(self.residence, self.workplace):
            raise ValueError("Dual-link credit exceeds smaller single charge")
        if (type(self.allowed) is not tuple or not 1 <= len(self.allowed) <= 4
                or any(type(x) is not str or x not in TAGS for x in self.allowed)
                or len(set(self.allowed)) != len(self.allowed)):
            raise ValueError("Require nonempty, distinct allowed departure labels")

    def losses(self):
        return dict(neither=0, home=self.residence-self.credit,
                    work=self.workplace-self.credit, both=self.residence+self.workplace-self.credit)


def identify(people: tuple[Person, ...], home: int, work: int, gain: int,
             *, both: int | None = None):
    """Return attained bounds, or an explicit infeasible result under restrictions.

    Every person starts both links at the focal site and retains them under
    restraint. Under extraction exactly one permitted label is chosen per
    person. Margins and optional overlap are stipulations, not predictions.
    """
    if (type(people) is not tuple or len(people) > 24
            or any(type(p) is not Person for p in people)
            or len({p.key for p in people}) != len(people)):
        raise ValueError("Require a roster of at most 24 uniquely identified people")
    n = len(people)
    if any(type(v) is not int or not 0 <= v <= n for v in (home, work)):
        raise ValueError("Home and work margins must lie within the opening roster")
    if type(gain) is not int or not 0 <= gain <= 10**12:
        raise ValueError("Require a bounded nonnegative integer direct gain")
    lo, hi = max(0, home+work-n), min(home, work)
    if both is not None and (type(both) is not int or not lo <= both <= hi):
        raise ValueError("Stipulated overlap outside logical support")
    if both is not None:
        lo = hi = both

    # Each state contains min and max lost receipts and paths after a fixed
    # prefix. Future feasibility depends only on the three used quotas.
    states = {(0, 0, 0): ((0, ()), (0, ()))}
    ordered = sorted(people, key=lambda p: p.key)
    for i, p in enumerate(ordered, 1):
        nxt = {}
        rem = n-i
        costs = p.losses()
        for (h, w, k), (mn, mx) in states.items():
            for tag in TAGS:
                if tag not in p.allowed:
                    continue
                dh, dw, dk = INCREMENTS[tag]
                nh, nw, nk = key = h+dh, w+dw, k+dk
                if (not nh <= home <= nh+rem or not nw <= work <= nw+rem
                        or nk > hi or nk+rem < lo):
                    continue
                trial_min = mn[0]+costs[tag], (*mn[1], tag)
                trial_max = mx[0]+costs[tag], (*mx[1], tag)
                if key in nxt:
                    old_min, old_max = nxt[key]
                    trial_min = min(old_min, trial_min)
                    trial_max = max(old_max, trial_max)
                nxt[key] = trial_min, trial_max
        states = nxt

    feasible = {k: row for (h, w, k), row in states.items()
                if h == home and w == work and lo <= k <= hi}
    if not feasible:
        return dict(feasible_overlaps=[], loss_interval=None, extraction_margin_interval=None,
                    minimum_loss=None, maximum_loss=None)

    low = min((mn, k) for k, (mn, _) in feasible.items())
    high = max((mx, k) for k, (_, mx) in feasible.items())

    def witness(extreme):
        (loss, tags), k = extreme
        return dict(loss=loss, extraction_margin=gain-loss, both=k,
                    labels=dict(zip((p.key for p in ordered), tags, strict=True)))

    return dict(feasible_overlaps=sorted(feasible), loss_interval=[low[0][0], high[0][0]],
                extraction_margin_interval=[gain-high[0][0], gain-low[0][0]],
                minimum_loss=witness(low), maximum_loss=witness(high))


def witness():
    roster = (Person("A", 9, 9, 1), Person("B", 2, 1, 1), Person("C", 1, 2, 1))
    restricted = (replace(roster[0], allowed=("neither",)), *roster[1:])
    return {
        "design": dict(people=[asdict(p) for p in roster], home=1, work=1, both=0, gain=5),
        "independent_maximum_relaxation": sum(max(p.losses()[tag] for p in roster)
                                              for tag in ("home", "work")),
        "unrestricted": identify(roster, 1, 1, 5, both=0),
        "A_cannot_lose_either_link_under_extraction": identify(restricted, 1, 1, 5, both=0),
    }


if __name__ == "__main__":
    print(json.dumps(witness(), sort_keys=True, indent=2))
