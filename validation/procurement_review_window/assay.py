"""Exact appeal and disclosure-window contrast on the procurement exit paths."""

from fractions import Fraction as F
from itertools import product
import json

from validation.procurement_exit.assay import (
    GAIN, PENALTY, PROJECT_FLAG_RATES, RANKINGS, outcome,
)


def evaluate(flag, confirm, timely, fragmented, charge_stage, capacity, ranks=RANKINGS):
    """The timing draw is conditional on confirmation, not on all findings."""
    flag, confirm, timely = map(F, (flag, confirm, timely))
    if not all(0 <= p <= 1 for p in (flag, confirm, timely)):
        raise ValueError("Conditional probabilities must be in [0,1]")
    if charge_stage not in ("initial", "confirmed"):
        raise ValueError("Expected initial or confirmed charge")
    masses = {
        "no_finding": 1 - flag,
        "reversed": flag * (1 - confirm),
        "late_confirmation": flag * confirm * (1 - timely),
        "timely_confirmation": flag * confirm * timely,
    }
    events = {}
    for stage, mass in masses.items():
        confirmed = stage in ("late_confirmation", "timely_confirmation")
        charge = stage != "no_finding" if charge_stage == "initial" else confirmed
        trace = outcome(stage != "no_finding", charge, stage == "timely_confirmation",
                        capacity, ranks)
        events[stage] = {"mass": mass, "trace": trace}
    def expected(stat):
        return sum(event["mass"] * stat(event["trace"]) for event in events.values())
    fine = expected(lambda t: t["penalty_paid"])
    loss = expected(lambda t: t["source_loss"])
    return {
        "events": events, "expected_penalty": fine, "expected_source_loss": loss,
        "expected_payoff": fragmented * GAIN - fine - loss,
        "expected_moves": expected(lambda t: len(t["moves"])),
        "expected_applicants": expected(lambda t: len(t["applicants"])),
    }


def contrast(confirm, timely, charge_stage, capacity=(1, 1), rates=PROJECT_FLAG_RATES):
    lawful, split = (
        evaluate(p, a, b, i == 1, charge_stage, capacity)
        for i, (p, a, b) in enumerate(zip(rates, confirm, timely, strict=True))
    )
    advantage = split["expected_payoff"] - lawful["expected_payoff"]
    return {"lawful": lawful, "fragmented": split, "split_advantage": advantage,
            "choice": "split" if advantage > 0 else "lawful" if advantage < 0 else "tie"}


def report():
    panels = {
        "immediate": ((1, 1), (1, 1)),
        "selective_no_delay": ((F("1/5"), F("9/10")), (1, 1)),
        "selective_exact_tie": ((F("1/5"), F("9/10")), (F("11/14"),) * 2),
        "selective_75pct_on_time": ((F("1/5"), F("9/10")), (F("3/4"),) * 2),
        "selective_80pct_on_time": ((F("1/5"), F("9/10")), (F("4/5"),) * 2),
        "lossy_no_delay": ((F("2/5"), F("4/5")), (1, 1)),
        "targeted_delay": ((F("1/5"), F("9/10")), (1, F("3/4"))),
    }
    rows = []
    for name, stage in product(panels, ("initial", "confirmed")):
        confirm, timely = panels[name]
        row = contrast(confirm, timely, stage)
        rows.append({"case": name, "charge_stage": stage, "confirm": confirm, "timely": timely,
                     "split_advantage": row["split_advantage"], "choice": row["choice"],
                     "lawful_expected_penalty": row["lawful"]["expected_penalty"],
                     "lawful_expected_receipt_loss": row["lawful"]["expected_source_loss"],
                     "split_expected_penalty": row["fragmented"]["expected_penalty"],
                     "split_expected_receipt_loss": row["fragmented"]["expected_source_loss"],
                     "lawful_expected_moves": row["lawful"]["expected_moves"],
                     "split_expected_moves": row["fragmented"]["expected_moves"]})
    return {"scope": "synthetic matched appeal and disclosure window; no regime estimates",
            "initial_flag_rates": PROJECT_FLAG_RATES, "gain": GAIN, "charge": PENALTY,
            "windows": rows,
            "trace": contrast(*panels["selective_75pct_on_time"], "confirmed")}


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
