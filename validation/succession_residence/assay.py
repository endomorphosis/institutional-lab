"""Explicit choice -> physical application -> next opening, on common branches."""

from dataclasses import asdict, replace
from fractions import Fraction as F
import json

from empirical.succession.observer import ObservedExecutiveWorld
from empirical.succession.retention import RetentionOffer
from empirical.succession.vacancy_policy import ChildPriorityWorld
from institutional_lab.paired_exit_assay import _digest, _rng_states
from validation.succession_vacancy_policy.assay import evaluate as vacancy_assay, fixture


def evaluate():
    forecast = vacancy_assay()["eligible_children"]
    candidate = forecast["inputs"]["children_in_fixture"][-1]
    nominations = {arm: forecast["outcomes"][arm]["current"]
                   for arm in ("original", "priority")}
    scenarios = {}
    for name, outside, fee_shock in (
        ("retention_flip", 3, False),
        ("both_request", 4, False),
        ("both_request_unaffordable_fee", 4, True),
    ):
        offer = RetentionOffer(F(1, 4), 2, outside, 6)
        arms = {}
        signatures = []
        for arm, cls in (("original", ObservedExecutiveWorld), ("priority", ChildPriorityWorld)):
            w, old, children = fixture(cls, "eligible_children")
            w.step()
            assert not w.people[old].alive and children[-1] == candidate
            h = next(h for h in w.households(0) if h[0] == candidate)
            destination = 1
            signatures.append(_digest(dict(report=w.report(), rng=_rng_states(w))))
            # Unexpected common fee, imposed after the forecast and intended
            # route are fixed. It affects payment, not the original decision.
            fee = 12 if fee_shock else w._movement_fee()
            w.mechanism_config = replace(w.mechanism_config, exit_enabled=True,
                                         movement_fee_per_adult=fee)
            stay = offer.stay(nominations[arm] == candidate)
            rng = _rng_states(w)
            inventory = w.inventory()
            portable_before = sum(w.people[p].food for p in h)
            before_sites = [w.people[p].group for p in h]
            movement = None if stay else w.apply_migration(h, destination, require_advantage=False)
            w.check()
            before_opening = sorted(p.pid for p in w.living(group=0, adult=True) if w._eligible(p))
            before_opening_children = [p for p in before_opening if old in w.people[p].parents]
            inventory_loss = inventory - w.inventory()
            arms[arm] = dict(nominated_if_no_move=nominations[arm] == candidate,
                             home_payoff=str(offer.payoff(nominations[arm] == candidate)),
                             requested=not stay, receipt=movement, household=h,
                             residence_before=before_sites,
                             residence_after=[w.people[p].group for p in h],
                             portable_food_before=portable_before,
                             portable_food_after=sum(w.people[p].food for p in h),
                             inventory_loss=inventory_loss, rng_unchanged=_rng_states(w) == rng,
                             destination=destination, movement_fee_per_adult=fee,
                             opening_eligible=before_opening,
                             opening_eligible_children=before_opening_children)
            w.mechanism_config = replace(w.mechanism_config, exit_enabled=False,
                                         movement_fee_per_adult=1)
            w.step()
            opening = next(o for o in w.executive_openings() if o.effective_tick == 2 and o.group == 0)
            arms[arm].update(opening=asdict(opening), old_office_end=opening.exit_evidence().name)
            if arm == "priority":
                row = next(o for o in w.vacancy_selections() if o.opening == 2 and o.group == 0)
                arms[arm]["priority_receipt"] = asdict(row)
        assert signatures[0] == signatures[1]
        scenarios[name] = dict(outside_net_payoff=outside, fee_shock=fee_shock,
                               common_prechoice_sha256=signatures[0], arms=arms)
    return dict(schema="institutional-lab/succession-residence/v1", candidate=candidate,
                siblings=children, conditional_no_move_choices=nominations,
                common_offer=dict(probability="1/4", home=2, office_increment=6),
                scenarios=scenarios)


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
