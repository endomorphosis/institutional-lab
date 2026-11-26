"""Completed moves: distinguish administration, reimbursement and net HAP."""
import json
from fractions import Fraction
from typing import NamedTuple

OIG_SOURCE = ("https://www.oversight.gov/sites/default/files/documents/"
              "reports/2020-09/2020-CH-0006.pdf#page=9")


class Settlement(NamedTuple):
    host_hap: int
    origin_reimbursement: int

    @property
    def host_net(self):
        return self.host_hap - self.origin_reimbursement

    @property
    def combined_net(self):
        return self.host_net + self.origin_reimbursement

    @property
    def gross_outflow(self):
        return self.host_hap + self.origin_reimbursement


def settle(periods):
    """Aggregate settled (integer cents, bill_origin) periods for one move."""
    hap = reimbursement = 0
    for cents, bill_origin in periods:
        if type(cents) is not int or cents < 0 or type(bill_origin) is not bool:
            raise ValueError("each period needs nonnegative integer cents and a billing boolean")
        hap += cents
        if bill_origin:
            reimbursement += cents
    return Settlement(hap, reimbursement)


def audit_benchmark():
    billed_months, other_months = 1821, 9053
    billed_hap, other_hap = 1817992, 4226055  # published whole dollars
    return {
        "source": OIG_SOURCE,
        "scope": "Marion County OR014, 2018; descriptive billed port-outs, not all moves",
        "billed_port_out": {"unit_months": billed_months, "hap_dollars": billed_hap},
        "not_ported_out": {"unit_months": other_months, "hap_dollars": other_hap},
        "combined": {"unit_months": billed_months + other_months,
                     "hap_dollars": billed_hap + other_hap},
        "billed_fraction_of_combined": {
            "unit_months": str(Fraction(billed_months, billed_months + other_months)),
            "hap": str(Fraction(billed_hap, billed_hap + other_hap)),
        },
        "billed_to_non_port_out_ratio": {
            "unit_months": str(Fraction(billed_months, other_months)),
            "hap": str(Fraction(billed_hap, other_hap)),
            "hap_per_unit_month": str(Fraction(billed_hap * other_months, other_hap * billed_months)),
        },
    }


def report():
    # Same household, completed geographic move, administrator and payment stream.
    stream = (80000, 95000, 90000)
    def row(flags):
        s = settle(zip(stream, flags, strict=True))
        return {"host_hap_cents": s.host_hap, "origin_reimbursement_cents": s.origin_reimbursement,
                "host_net_cents": s.host_net, "combined_net_cents": s.combined_net,
                "gross_agency_outflow_cents": s.gross_outflow}

    return {
        "observed": audit_benchmark(),
        "synthetic_matched_move": {
            "excludes": ["administrative fees", "reimbursement lags", "funding constraints",
                         "behavioral responses"],
            "completed_moves_each": 1,
            "hap_stream_cents_each": stream,
            "all_billed": row((True, True, True)),
            "all_absorbed": row((False, False, False)),
            "first_two_billed": row((True, True, False)),
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=1, sort_keys=True))
