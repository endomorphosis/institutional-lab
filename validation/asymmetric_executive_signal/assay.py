"""Sharp resident-loss bounds with equal mean accuracy and asymmetric errors."""
from fractions import Fraction as F
from itertools import product
import json

from validation.matched_exit_oversight import assay as prior

STATES = ("tight", "roomy")
Q_VALUES = (F(3, 5), F(3, 4), F(9, 10), F(73, 76), F(39, 40), F(1))
PLACEMENTS = {"ownership": None, "aligned_oversight": {"tight": F(1, 4), "roomy": F(1)},
              "swapped_oversight": {"tight": F(1), "roomy": F(1, 4)}}


def compare(worlds, q, t):
    """Both arms see the same classifier; r=2q-t fixes its mean accuracy."""
    if type(q) is not F or type(t) is not F or not F(1, 2) < q <= 1 or not 2*q-1 <= t <= 1:
        raise ValueError("need exact q in (1/2, 1] and t in [2q-1, 1]")
    r = 2*q-t
    joint = ((t/2, (1-t)/2), ((1-r)/2, r/2))
    arms = {}
    for name, implementation in PLACEMENTS.items():
        audit = ({s: prior.enforcement(implementation[s], prior.MONITOR_COST+prior.ACTION_COST)
                  for s in STATES} if implementation else {})
        cost = [audit[s]["private_expected_penalty"] if audit
                else worlds[s]["owner_loss_if_extraction"] for s in STATES]

        def metrics(policy):
            fractions = [sum(x*y for x, y in zip(row, policy)) for row in joint]
            return dict(
                extract_on=[s for s, take in zip(STATES, policy) if take],
                private_surplus=sum(w*(prior.GAIN-c) for w, c in zip(fractions, cost)),
                extraction_rate=sum(fractions),
                extraction_given_state={s: 2*w for s, w in zip(STATES, fractions)},
                origin_loss_per_adult=sum(w*worlds[s]["resident_loss_if_extraction"]/worlds[s]["mass"]
                                          for s, w in zip(STATES, fractions)),
                mean_departures=sum(w*worlds[s]["departures_if_extraction"] for s, w in zip(STATES, fractions)),
                oversight_resource_cost=(F(sum(a["fixed_monitoring_cost"] for a in audit.values()), 2)
                                          + sum(w*audit[s]["expected_response_cost_if_extraction"]
                                                for s, w in zip(STATES, fractions))) if audit else F(0),
            )

        policies = [metrics(a) for a in product((0, 1), repeat=2)]
        maximum = max(p["private_surplus"] for p in policies)
        best = [p for p in policies if p["private_surplus"] == maximum]
        label = "roomy" if name == "swapped_oversight" else "tight"
        if len(best) != 1 or best[0]["extract_on"] != [label]:
            raise ArithmeticError("expected a unique selective policy")
        arms[name] = best[0]
    o, s = (arms[k] for k in ("ownership", "swapped_oversight"))
    gap = o["origin_loss_per_adult"]-s["origin_loss_per_adult"]
    rate_gap = o["extraction_rate"]-s["extraction_rate"]
    harm = {s: worlds[s]["resident_loss_if_extraction"]/worlds[s]["mass"] for s in STATES}
    if gap != (harm["tight"]+harm["roomy"])/2*rate_gap+(harm["tight"]-harm["roomy"])/2*(2*q-1):
        raise ArithmeticError("loss gap identity failed")
    return dict(tight_correct=t, roomy_correct=r, arms=arms,
                owner_minus_swapped_loss=gap, owner_minus_swapped_extraction=rate_gap)


def report():
    prior.verify()
    profile = prior.load_capacity_profile()
    worlds = {s: prior.build_world(profile, s, prior.WORLDS[s]) for s in STATES}
    harm = {s: worlds[s]["resident_loss_if_extraction"]/worlds[s]["mass"] for s in STATES}
    total, diff = harm["tight"]+harm["roomy"], harm["tight"]-harm["roomy"]
    cases = []
    for q in Q_VALUES:
        witnesses = {k: compare(worlds, q, t)
                     for k, t in (("min", 2*q-1), ("symmetric", q), ("max", F(1)))}
        center, radius = diff*(2*q-1)/2, total*(1-q)
        bounds = [center-radius, center+radius]
        if bounds != [witnesses[k]["owner_minus_swapped_loss"] for k in ("min", "max")]:
            raise ArithmeticError("extremal allocations failed to attain loss bounds")
        cases.append(dict(overall_accuracy=q, sharp_loss_gap_bounds=bounds, witnesses=witnesses))
    return dict(
        schema="institutional-lab/asymmetric-executive-signal/v1",
        scope="Conditional matched mechanism; synthetic classifier, no new evidence or regime ranking.",
        gain=prior.GAIN, prior_tight_probability=F(1, 2),
        reversal_possible_below=(total+diff/2)/(total+diff),
        worlds=worlds, cases=cases,
    )


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
