"""One preapproval funding ground, not a move, approval, payment, or legal opinion."""
from collections import Counter
import hashlib
from html.parser import HTMLParser
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = HERE / "preapproval_sources.json"
STATES = (False, True, None)
SCHEMA = "institutional-lab/voucher-portability-preapproval/v1"


def hap_increase(current_cents, proposed_cents):
    """A strict increase in quoted comparable HAP; missing stays missing."""
    for value in (current_cents, proposed_cents):
        if value is not None and (type(value) is not int or value < 0):
            raise ValueError("require nonnegative integer cents or None")
    return proposed_cents > current_cents if None not in (current_cents, proposed_cents) else None


def funding_ground(bills_origin, hap_rises, origin_shortfall):
    """Partial identification of only the billed-increase-origin-shortfall ground."""
    observed = (bills_origin, hap_rises, origin_shortfall)
    if any(x is not None and type(x) is not bool for x in observed):
        raise ValueError("each input must be True, False, or None for unknown")
    outcomes = {all(actual) for actual in product(
        *((False, True) if x is None else (x,) for x in observed))}
    return ("present" if outcomes == {True} else "absent" if outcomes == {False} else "unresolved")


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.in_hidden = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style"}:
            self.in_hidden += 1

    def handle_endtag(self, tag):
        if tag in {"script", "style"}:
            self.in_hidden -= 1

    def handle_data(self, data):
        if self.in_hidden == 0:
            self.parts.append(data)


def verify_sources(directory):
    """Check the exact retained captures and narrow normalized text locators."""
    receipt = json.loads(SOURCES.read_bytes())
    markers = {
        "redding-portability.html": ("As of June 2026", "cannot financially support", "billing all vouchers"),
        "ecfr-982-354.html": ("within 10 business days", "may deny permission"),
        "ecfr-982-355.html": ("confirmed delivery method", "cost of the HAP will increase",
                              "cannot reverse its decision", "must issue the family a voucher"),
    }
    pins = receipt["source_snapshots"]
    if set(pins) != set(markers):
        raise ValueError("unexpected source set")
    for filename, pin in pins.items():
        data = (directory / filename).read_bytes()
        if len(data) != pin["bytes"] or hashlib.sha256(data).hexdigest() != pin["sha256"]:
            raise ValueError(f"snapshot changed: {filename}")
        parser = _Text()
        parser.feed(data.decode("utf-8"))
        text = " ".join(" ".join(parser.parts).split())
        if not all(term in text for term in markers[filename]):
            raise ValueError(f"policy locator not found: {filename}")
    return len(pins)


def evaluate():
    rows = []
    for label, billed, hap, shortage in (
        ("billed_increase_shortfall", True, 95_000, True),
        ("absorbed_same_household_and_unit", False, 95_000, True),
        ("billed_same_cost", True, 80_000, True),
        ("billed_increase_no_shortfall", True, 95_000, False),
        ("payer_unverified_increase_shortfall", None, 95_000, True),
        ("absorbed_cost_and_shortfall_unverified", False, None, None),
    ):
        rise = hap_increase(80_000, hap)
        rows.append(dict(case=label, bills_origin=billed, current_hap_cents=80_000,
                         proposed_hap_cents=hap, hap_rises=rise, origin_shortfall=shortage,
                         funding_ground=funding_ground(billed, rise, shortage)))
    return dict(schema=SCHEMA, synthetic_controls=rows,
                partial_state_counts=dict(Counter(funding_ground(*s) for s in product(STATES, repeat=3))),
                scope="Logical input patterns and hypothetical quotes; no probabilities, actual denials, "
                      "completed moves, funding calibration, or model-regime comparisons.")


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path, help="Optional exact raw policy captures")
    args = parser.parse_args()
    report = evaluate()
    if args.source_dir is not None:
        report["raw_snapshots_verified"] = verify_sources(args.source_dir)
    print(json.dumps(report, sort_keys=True, indent=2))
