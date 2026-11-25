"""Exact matched procurement, disclosure, and two-destination exit assay."""

from fractions import Fraction as F
import json


GAIN = F("5/2")
PENALTY = 4
SOURCE_RECEIPT = 2
# Unconditional mass of one finding after audit coverage: q=1/2.
PROJECT_FLAG_RATES = (F("1/20"), F("2/5"))  # lawful, fragmented
LEDGER_FLAG_RATES = (F("1/20"), F("1/20"))
# Fixed priority order; rankings are already net of moving costs.
RANKINGS = (("h1", ("B", "C")), ("h2", ("C", "B")), ("h3", ("B",)))
CAPACITY = {"full": (0, 0), "one_vacancy": (1, 0), "two_vacancies": (1, 1)}


def settle(released, capacity, ranks=RANKINGS):
    """One application round, with ranked fallback and immediate settlement."""
    if len(capacity) != 2 or any(not isinstance(c, int) or c < 0 for c in capacity):
        raise ValueError("Expected two nonnegative integer destination capacities")
    remaining = dict(zip(("B", "C"), capacity))
    applicants, proposals, moves, blocked = [], [], [], []
    if released:
        for person, preferences in ranks:
            if not preferences:
                continue
            applicants.append(person)
            for place in preferences:
                accepted = remaining[place] > 0
                proposals.append((person, place, accepted))
                if accepted:
                    remaining[place] -= 1
                    moves.append((person, place))
                    break
            else:
                blocked.append(person)
    destination_receipts = {place: SOURCE_RECEIPT * sum(d == place for _, d in moves)
                            for place in remaining}
    return {
        "applicants": applicants, "proposals": proposals, "blocked": blocked, "moves": moves,
        "remaining_vacancies": remaining,
        "source_receipts": SOURCE_RECEIPT * (len(ranks) - len(moves)),
        "destination_receipts": destination_receipts,
    }


def outcome(flag, private_charge, release, capacity, ranks=RANKINGS):
    """The same finding may enter sanction and disclosure paths."""
    trace = settle(flag and release, capacity, ranks)
    return {
        **trace, "penalty_paid": PENALTY if flag and private_charge else 0,
        "source_loss": SOURCE_RECEIPT * len(trace["moves"]),
    }


def evaluate(rate, fragmented, private_charge, release, capacity, ranks=RANKINGS):
    rate = F(rate)
    if not 0 <= rate <= 1:
        raise ValueError("Finding probability outside [0,1]")
    events = ((1 - rate, outcome(False, private_charge, release, capacity, ranks)),
              (rate, outcome(True, private_charge, release, capacity, ranks)))
    penalty = sum(prob * trace["penalty_paid"] for prob, trace in events)
    lost = sum(prob * trace["source_loss"] for prob, trace in events)
    applications = sum(prob * len(trace["applicants"]) for prob, trace in events)
    moves = sum(prob * len(trace["moves"]) for prob, trace in events)
    return {
        "finding_probability": rate, "expected_penalty": penalty,
        "expected_source_receipt_loss": lost, "expected_applicants": applications,
        "expected_moves": moves, "expected_payoff": GAIN * fragmented - penalty - lost,
    }


def contrast(private_charge, release, capacity, rates=PROJECT_FLAG_RATES, ranks=RANKINGS):
    lawful, fragmented = (evaluate(rate, j == 1, private_charge, release, capacity, ranks)
                           for j, rate in enumerate(rates))
    advantage = fragmented["expected_payoff"] - lawful["expected_payoff"]
    return {
        "lawful": lawful, "fragmented": fragmented,
        "split_advantage": advantage,
        "choice": "split" if advantage > 0 else "lawful" if advantage < 0 else "tie",
    }


def report():
    levels = {"neither": (False, False), "private_only": (True, False),
              "public_only": (False, True), "both": (True, True)}
    panel = {name: {level: contrast(private, public, seats)
                   for level, (private, public) in levels.items()}
             for name, seats in CAPACITY.items()}
    return {
        "scope": "synthetic three-jurisdiction mechanism, no regime estimates",
        "inputs": {"source": "A", "gain": GAIN, "penalty": PENALTY,
                   "source_receipt_per_household": SOURCE_RECEIPT,
                   "ranked_destinations_if_public_finding": RANKINGS,
                   "capacities_B_C": CAPACITY},
        "factorial": panel,
        "conditional_public_traces": {name: settle(True, seats)
                                      for name, seats in CAPACITY.items()},
        "ledger_only_signal_control": contrast(True, True, (1, 1), LEDGER_FLAG_RATES),
        "no_resident_disutility_control": contrast(
            True, True, (1, 1), ranks=tuple((person, ()) for person, _ in RANKINGS)),
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
