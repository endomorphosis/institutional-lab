"""Review the stored ledger/protocol without invoking its runner or offer class."""

from fractions import Fraction as F
import json
from pathlib import Path


def check(report):
    candidate = report["candidate"]
    younger, older = report["siblings"]
    assert candidate == older
    reference = report["conditional_no_move_choices"]
    economics = report["common_offer"]
    p = F(economics["probability"])
    signatures = set()
    expected = {"retention_flip": {"original": 6, "priority": 23},
                "both_request": {"original": 6, "priority": 22},
                "both_request_unaffordable_fee": {"original": 6, "priority": 23}}
    assert set(report["scenarios"]) == set(expected)
    for name, scenario in report["scenarios"].items():
        signatures.add(scenario["common_prechoice_sha256"])
        arms = scenario["arms"]
        assert arms["original"]["movement_fee_per_adult"] == arms["priority"]["movement_fee_per_adult"]
        for arm, r in arms.items():
            nominated = reference[arm] == candidate
            nonvacancy = economics["home"]
            vacancy = nonvacancy + economics["office_increment"] * nominated
            total = (p.denominator - p.numerator) * nonvacancy + p.numerator * vacancy
            assert F(r["home_payoff"]) == F(total, p.denominator)
            assert r["requested"] == (total < p.denominator * scenario["outside_net_payoff"])
            assert r["nominated_if_no_move"] == nominated
            assert r["household"] == [candidate] and r["residence_before"] == [0]
            assert r["destination"] == 1 and r["rng_unchanged"]
            receipt = r["receipt"]
            if r["requested"]:
                assert receipt["household"] == r["household"]
                assert receipt["origin"] == 0 and receipt["destination"] == 1
                assert receipt["accepted"] == (r["portable_food_before"] - 2 >= r["movement_fee_per_adult"])
            else:
                assert receipt is None
            if receipt and receipt["accepted"]:
                assert receipt["admission"]["accepted"] and receipt["public_resources_moved"] == 0
                assert sum(debit for _, debit in receipt["payment_sources"]) == receipt["food_cost"]
                assert r["inventory_loss"] == receipt["food_cost"] == r["movement_fee_per_adult"]
                assert r["residence_after"] == [1]
            else:
                assert r["inventory_loss"] == 0 and r["residence_after"] == [0]
                if receipt:
                    assert receipt["reason"] == "moving_food"
            assert r["portable_food_before"] - r["portable_food_after"] == r["inventory_loss"]
            pool = r["opening_eligible"]
            children = [younger] + ([older] if r["residence_after"] == [0] else [])
            assert (candidate in pool) == (r["residence_after"] == [0])
            assert r["opening_eligible_children"] == children
            opening = r["opening"]
            assert opening["group"] == 0 and opening["effective_tick"] == 2
            assert not opening["previous_alive"] and r["old_office_end"] == "DEATH"
            selected = pool[2 % len(pool)] if arm == "original" else children[-1]
            assert opening["current"] == selected == expected[name][arm]
            if arm == "priority":
                assert r["priority_receipt"]["eligible"] == pool
                assert r["priority_receipt"]["eligible_children"] == children
                assert r["priority_receipt"]["chosen"] == selected
                assert r["priority_receipt"]["used_child_priority"]
    assert len(signatures) == 1
    # Project away payoffs, fees and application receipts. These published
    # residence/succession outcomes do not identify the request status.
    rows = report["scenarios"]
    decided = rows["retention_flip"]["arms"]["priority"]
    rejected = rows["both_request_unaffordable_fee"]["arms"]["priority"]
    project = lambda r: (r["residence_after"], r["opening"], r["priority_receipt"])
    assert project(decided) == project(rejected)
    assert not decided["requested"] and rejected["requested"]
    assert rejected["receipt"]["reason"] == "moving_food"
    print("Independent receipt reconstruction validated 6 applications/decisions and openings.")


if __name__ == "__main__":
    check(json.loads(Path(__file__).with_name("report.json").read_text()))
