"""Matched accountability when executives observe only a noisy capacity label."""
from fractions import Fraction as F
from itertools import product
import json

from validation.matched_exit_oversight import assay as prior

STATES = ("tight", "roomy")
ACCURACIES = (F(1, 2), F(7, 12), F(3, 5), F(3, 4), F(1))
GAINS = (450, 500, 550)
IMPLEMENTATION = {
    "state_aligned_oversight": {"tight": F(1, 4), "roomy": F(1)},
    "state_swapped_oversight": {"tight": F(1), "roomy": F(1, 4)},
}
METRICS = ("extraction_rate", "resident_loss_per_origin_adult", "mean_departures", "oversight_cost")


def evaluate(worlds, accuracy, gain, implementation=None):
    if type(accuracy) is not F or not F(1, 2) <= accuracy <= 1:
        raise ValueError("accuracy must be an exact rational in [1/2, 1]")
    if type(gain) is not int or gain < 0:
        raise ValueError("gain must be a nonnegative integer")
    if set(worlds) != set(STATES) or len({w["mass"] for w in worlds.values()}) != 1:
        raise ValueError("expected the matched two-world frame")

    audit = ({s: prior.enforcement(implementation[s], prior.MONITOR_COST+prior.ACTION_COST)
              for s in STATES} if implementation is not None else {})
    consequence = {s: (audit[s]["private_expected_penalty"] if audit
                       else worlds[s]["owner_loss_if_extraction"]) for s in STATES}
    mass = {s: {label: (accuracy if s == label else 1-accuracy)/2 for label in STATES} for s in STATES}
    posterior_consequence = {
        label: 2*sum(mass[s][label]*consequence[s] for s in STATES) for label in STATES
    }

    def policy(actions):
        true_state_extraction = {s: 2*sum(mass[s][label]*actions[i]
                                         for i, label in enumerate(STATES)) for s in STATES}
        weights = {s: p/2 for s, p in true_state_extraction.items()}
        return dict(
            extract_on=[label for label, take in zip(STATES, actions) if take],
            extraction_by_true_state=true_state_extraction,
            private_surplus=sum(weights[s]*(gain-consequence[s]) for s in STATES),
            extraction_rate=sum(weights.values()),
            resident_loss_per_origin_adult=sum(weights[s]*worlds[s]["resident_loss_if_extraction"] /
                                               worlds[s]["mass"] for s in STATES),
            mean_departures=sum(weights[s]*worlds[s]["departures_if_extraction"] for s in STATES),
            oversight_cost=(F(sum(a["fixed_monitoring_cost"] for a in audit.values()), 2)
                            + sum(weights[s]*audit[s]["expected_response_cost_if_extraction"]
                                  for s in STATES)) if audit else F(0),
        )

    policies = [policy(a) for a in product((False, True), repeat=len(STATES))]
    best_value = max(p["private_surplus"] for p in policies)
    best = [p for p in policies if p["private_surplus"] == best_value]
    return dict(
        conditional_cost_if_extract=consequence,
        posterior_cost_if_extract=posterior_consequence,
        private_optimum=best_value,
        optimal_pure_policies=best,
        optimal_ranges={k: [min(p[k] for p in best), max(p[k] for p in best)] for k in METRICS},
    )


def report():
    prior.verify()
    profile = prior.load_capacity_profile()
    worlds = {name: prior.build_world(profile, name, slots) for name, slots in prior.WORLDS.items()}
    return dict(
        schema="institutional-lab/noisy-executive-accountability/v1",
        scope="Conditional model assay. Executive observes a symmetric noisy label; residents and allocator "
              "respond to the actual world and action. No new empirical calibration.",
        true_state_prior={s: F(1, 2) for s in STATES},
        worlds=worlds,
        cases=[
            dict(gain=g, accuracy=q, arms={
                "ownership": evaluate(worlds, q, g),
                **{name: evaluate(worlds, q, g, placement) for name, placement in IMPLEMENTATION.items()},
            })
            for g, q in product(GAINS, ACCURACIES)
        ],
    )


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2, default=str))
