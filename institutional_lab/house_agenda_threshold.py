"""Fixed-other threshold contrasts: agenda signatures and floor tallies are distinct."""
from dataclasses import dataclass
from datetime import date

BALLOTS = ("absent", "affirmative", "negative")
RULES = ("strict_majority", "two_thirds_inclusive")


def signature_gate(other_signatures: int, threshold: int) -> dict:
    """Compare zero/one contribution against a fixed signature count, not headcount."""
    if (type(other_signatures) is not int or other_signatures < 0
            or type(threshold) is not int or threshold < 1):
        raise ValueError("nonnegative other signatures and positive integer threshold required")
    before = other_signatures >= threshold
    after = other_signatures + 1 >= threshold
    return {"without": other_signatures, "with": other_signatures + 1, "threshold": threshold,
            "met_without": before, "met_with": after, "single_signature_pivotal": after and not before}


def replacement_vote(yes: int, no: int, rule: str, observed: str) -> dict:
    """One observed slot, deleting or reassigning it; behavior and quorum are held fixed."""
    if (type(yes) is not int or type(no) is not int or min(yes, no) < 0
            or rule not in RULES or observed not in BALLOTS):
        raise ValueError("invalid tally, rule or ballot")
    others_yes, others_no = yes - int(observed == "affirmative"), no - int(observed == "negative")
    if min(others_yes, others_no) < 0:
        raise ValueError("observed ballot missing from its tally")
    variants = {}
    for ballot in BALLOTS:
        a, b = others_yes + int(ballot == "affirmative"), others_no + int(ballot == "negative")
        n = a + b
        minimum = (n // 2 + 1 if rule == "strict_majority" else (2*n + 2)//3) if n else None
        variants[ballot] = {"affirmative": a, "negative": b, "voting": n,
                            "affirmative_required": minimum,
                            "passes": a >= minimum if minimum is not None else None}
    passed = {x["passes"] for x in variants.values()}
    return {"rule": rule, "quorum_held_fixed": True, "observed_ballot": observed,
            "other_affirmative": others_yes, "other_negative": others_no, "variants": variants,
            "single_ballot_pivotal": len(passed) > 1 if None not in passed else None}


@dataclass(frozen=True)
class AgendaDates:
    poll: date
    certification: date
    oath: date
    signature: date
    entered: date
    separate_passage: date
    tabled: date

    def calendar_day_lags(self) -> dict:
        ds = (self.poll, self.certification, self.oath, self.signature, self.entered,
              self.separate_passage, self.tabled)
        if any(type(x) is not date for x in ds) or any(b < a for a,b in zip(ds,ds[1:])):
            raise ValueError("civil dates in observed order required")
        return {"poll_to_certification": (self.certification-self.poll).days,
                "certification_to_oath": (self.oath-self.certification).days,
                "poll_to_oath": (self.oath-self.poll).days,
                "oath_to_signature": (self.signature-self.oath).days,
                "signature_to_entry": (self.entered-self.signature).days,
                "entry_to_alternate_passage": (self.separate_passage-self.entered).days,
                "alternate_passage_to_tabling": (self.tabled-self.separate_passage).days}
