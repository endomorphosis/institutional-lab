"""Published-cell benchmark, not a plant-level regression replication."""

import argparse
from decimal import Decimal as D, localcontext
import json
from pathlib import Path


SOURCE = Path(__file__).with_name("published_cells.json")
PENALTIES = ("closure_directions", "bank_guarantees", "equipment_mandates", "utility_disconnections")
NORMAL_95 = D("1.96")
BONFERRONI_95_FOUR = D("2.50")


def printed_radius(value: str) -> D:
    """Half the last displayed place, including trailing printed zeroes."""
    return D(5).scaleb(D(value).as_tuple().exponent - 1)


def contrast_interval(a: str, sa: str, b: str, sb: str, critical: D) -> tuple[D, D]:
    """Cauchy-Schwarz upper bound on contrast SE, widened for printed precision."""
    if D(sa) <= 0 or D(sb) <= 0 or critical <= 0:
        raise ValueError("standard errors and critical value must be positive")
    center = D(a) - D(b)
    worst_se = D(sa) + printed_radius(sa) + D(sb) + printed_radius(sb)
    half_width = critical * worst_se + printed_radius(a) + printed_radius(b)
    return center - half_width, center + half_width


def wald_interval(effect: str, se: str) -> list[str]:
    half_width = NORMAL_95 * D(se)
    return [str(D(effect) - half_width), str(D(effect) + half_width)]


def build_report(cells: dict) -> dict:
    with localcontext() as ctx:
        ctx.prec = 28
        ii = cells["table_ii"]
        names = (
            ("A", "total_inspections"), ("B", "perceived_inspections_2010"),
            ("C", "any_reading"), ("C", "any_above_limit"), ("C", "citations"),
            ("C", "closure_warnings"), *(("C", penalty) for penalty in PENALTIES),
        )
        source_rows = {}
        for panel, key in names:
            control, treatment, itt, se, *_ = ii[panel]["cells"][key]
            source_rows[key] = {
                "panel": panel, "control": control, "treatment": treatment,
                "adjusted_itt": itt, "se": se, "nominal_wald_95": wald_interval(itt, se),
            }
        citations = source_rows["citations"]
        contrasts = {}
        for key in PENALTIES:
            row = source_rows[key]
            args = citations["adjusted_itt"], citations["se"], row["adjusted_itt"], row["se"]
            single = contrast_interval(*args, NORMAL_95)
            simultaneous = contrast_interval(*args, BONFERRONI_95_FOUR)
            contrasts[key] = {
                "adjusted_itt_difference": str(D(args[0]) - D(args[2])),
                "nominal_95_unknown_covariance_rounding_envelope": [str(x) for x in single],
                "family_95_four_contrasts_envelope": [str(x) for x in simultaneous],
                "strictly_positive_family_lower_bound": simultaneous[0] > 0,
            }
        iii = cells["table_iii_b"]
        factorial = {}
        for outcome, ix in (("pollution_standardized", 0), ("compliance_indicator", 2)):
            terms = {name: (row[ix], row[ix + 1]) for name, row in iii["effects"].items()}
            factorial[outcome] = {
                "n_plant_pollutants": iii["n"][ix // 2],
                "control_mean": iii["control_means"][ix // 2],
                "terms": {
                    name: {"adjusted_itt": effect, "plant_cluster_se": se,
                           "nominal_wald_95": wald_interval(effect, se)}
                    for name, (effect, se) in terms.items()
                },
                "additive_no_interaction_point_only": str(D(terms["inspection"][0]) + D(terms["audit"][0])),
                "joint_vs_neither_point_only": str(sum(D(t[0]) for t in terms.values())),
            }
        return {
            "schema": "institutional-lab/regulatory-discretion-report/v1",
            "evidence": "published_table_cells_not_microdata",
            "selected_table_ii": source_rows,
            "table_ii_citation_minus_each_penalty": contrasts,
            "table_iii_b_factorial": factorial,
            "contrasts_in_scope": "separate contrasts of adjusted plant-level count outcomes; not transitions",
            "contrast_inference": "asymptotic, unknown covariance and printed rounding; four-comparison Bonferroni critical value rounded upward",
            "scope": "random assignment to additional random inspections atop discretionary baseline, not randomized discretion in isolation",
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cells", type=Path, default=SOURCE)
    args = parser.parse_args()
    cells = json.loads(args.cells.read_text())
    print(json.dumps(build_report(cells), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
