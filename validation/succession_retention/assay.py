"""Use conditional choices from paired engine branches as inputs, not selection labels."""

from fractions import Fraction as F
import json

from empirical.succession.retention import RetentionOffer
from validation.succession_vacancy_policy.assay import evaluate as evaluate_vacancy


def evaluate():
    outcomes = evaluate_vacancy()["eligible_children"]
    candidate = outcomes["inputs"]["children_in_fixture"][-1]
    scheduled = {k: outcomes["outcomes"][k]["current"]
                 for k in ("original", "priority")}
    scenarios = {}
    for label, offer in {
        "flips": RetentionOffer(F(1,4),2,3,6),
        "outside_gain_too_large": RetentionOffer(F(1,4),2,4,6),
        "ties_stay": RetentionOffer(F(1,4),2,3,4),
        "vacancy_not_expected": RetentionOffer(F(0),2,3,6),
        "office_is_a_burden": RetentionOffer(F(1,4),3,3,-2),
    }.items():
        scenarios[label] = {
            "belief": offer.probability, "outside": offer.outside,
            "home_excluding_office": offer.home, "office_increment": offer.office_increment,
            "choices": {arm: {"conditional_nomination": selected == candidate,
                              "stay_payoff": offer.payoff(selected == candidate),
                              "stay": offer.stay(selected == candidate)}
                        for arm, selected in scheduled.items()},
        }
    return {"candidate":candidate, "conditional_engine_choices":scheduled,
            "does_not_move_any_simulated_person": True, "scenarios":scenarios}


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True, default=str))
