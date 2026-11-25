"""Replay NSW housing aggregates without equating stocks, events, and cohorts."""

from fractions import Fraction as F
import json

AUDIT = "https://www.audit.nsw.gov.au/sites/default/files/documents/Final%20report%20-%20Social%20Housing.pdf"
OPENING = ("https://csi.nsw.gov.au/content/dam/dcj/dcj-website/documents/about-us/"
           "facsiar/research-seminars/past-seminars/2024/Peter-Reily-Slides-.pdf")
# June 2023 opening, FY2023–24 additions and tenancies, June 2024 ending.
STOCK_FLOW = {
    "general": (48307, 9688, 1979, 46904),
    "priority": (7573, 8657, 6278, 9428),
}
TENANCIES = {
    "2020–21": (3719, 5635),
    "2021–22": (2978, 5330),
    "2022–23": (2486, 5732),
    "2023–24": (1979, 6278),
}


def bridge(opening, additions, housed, ending):
    return {"opening_active": opening, "additions": additions, "new_tenancies": housed,
            "ending_active": ending, "net_other_reductions": opening+additions-housed-ending,
            "housed_divided_by_opening_plus_additions": F(housed, opening+additions)}


def closure_witness(gap_general, gap_priority, net_upgrade):
    """Counterfactual homogeneous accounting; not a classification of observed exits."""
    g, p = gap_general-net_upgrade, gap_priority+net_upgrade
    if g < 0 or p < 0:
        raise ValueError("Non-housing reductions cannot be negative in this stylized ledger")
    return {"net_general_to_priority": net_upgrade, "other_general_reductions": g,
            "other_priority_reductions": p, "overall_other_reductions": g+p}


def placement_mix(baseline, end):
    n0, n1 = sum(baseline), sum(end)
    s0, s1 = F(baseline[0], n0), F(end[0], n1)
    volume_first = (n1-n0)*s0, n1*(s1-s0)
    mix_first = (n1-n0)*s1, n0*(s1-s0)
    return {
        "general_tenancy_change": end[0]-baseline[0],
        "priority_tenancy_change": end[1]-baseline[1],
        "all_tenancies_change": n1-n0,
        "general_share_baseline_end": [s0, s1],
        "volume_first_volume_and_mix": volume_first,
        "mix_first_volume_and_mix": mix_first,
        "symmetric_volume_and_mix": tuple((a+b)/2 for a, b in zip(volume_first, mix_first)),
    }


def report():
    parts = {k: bridge(*v) for k, v in STOCK_FLOW.items()}
    total = bridge(*(sum(v) for v in zip(*STOCK_FLOW.values())))
    g, p = (parts[k]["net_other_reductions"] for k in ("general", "priority"))
    active = total["ending_active"]
    return {
        "sources": {"opening": OPENING, "audit": AUDIT},
        "period": "NSW financial year 2023–24; stock dates 30 June 2023 and 30 June 2024",
        "bridge_by_category": parts, "bridge_total": total,
        "compatible_simplified_accounting": {
            "scope": "only nonnegative other removals and net category changes; not observed causes",
            "signed_net_general_to_priority_range": [-p, g],
            "endpoints_and_no_net_reclassification": [closure_witness(g, p, r)
                                                       for r in (-p, 0, g)],
        },
        "new_tenancies_general_priority_by_year": TENANCIES,
        "tenancy_mix_arithmetic": placement_mix(TENANCIES["2020–21"], TENANCIES["2023–24"]),
        "age_stock": {
            "source_wording_over_counts_by_years_already_waited": {5: 18800, 10: 6000, 20: 750},
            "strict_lower_share_of_active_register": {k: F(n, active)
                                                     for k, n in ((5, 18800), (10, 6000), (20, 750))},
        },
        "published_median_wait_among_new_tenancies_months": {
            "general": "20.1", "priority": "3.5",
        },
        "offer_records_separate_denominator": {
            "accepted_published_rounded_percent": 60, "refused": 4478, "withdrawn": 3280,
            "duplicate_offers_possible": True,
            "june_2024_mean_shortlist_to_signing_days": "32.7",
            "internal_benchmark_days": 9,
        },
    }


if __name__ == "__main__":
    print(json.dumps(report(), default=str, indent=1, sort_keys=True))
