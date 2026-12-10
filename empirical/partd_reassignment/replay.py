"""Reproduce the two published Part D slices; run separate ownership witnesses."""
from __future__ import annotations

import argparse
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
JAN = ("any_plan_switch", "active_plan_switch", "active_benchmark_switch", "passive_reassignment")
DEC = ("changed_plan", "made_active_choice")


def capture(text: str, pattern: str, name: str) -> tuple[str, ...]:
    matches = list(re.finditer(pattern, text, re.MULTILINE))
    if len(matches) != 1:
        raise ValueError(f"{name}: expected exactly one matching line")
    return matches[0].groups()


def milli(cell: str) -> int:
    if cell == "0":
        return 0
    return int(cell.replace(".", ""))


def pdf_page(data: bytes, page: int) -> str:
    p = str(page)
    return subprocess.run(["pdftotext", "-f", p, "-l", p, "-layout", "-", "-"],
                          input=data, capture_output=True, check=True, timeout=30).stdout.decode()


def table(text: str, number: int) -> dict:
    header = {2: "Regression Discontinuity", 5: "Difference-in-Difference"}[number]
    expected_footer = {2: 40, 5: 43}[number]
    if f"Table {number}: {header}" not in text or text.split()[-1:] != [str(expected_footer)]:
        raise ValueError(f"wrong Table {number} or printed page")
    num = r"(0\.\d{3}|0)"
    se = rf"\({num}\)"
    if number == 2:
        def line(label, token):
            return rf"^ *{label} +{(' +'.join([token] * 4))} *$"
        rows = [capture(text, line(label, token), label) for label, token in (
            ("Beneficiary Faced Default", num), ("of Plan Reassignment", se),
            ("Average Value for", num))]
        ordered = dict(zip(JAN, (dict(zip(("estimate", "standard_error", "control_average"),
                                           map(milli, cells))) for cells in zip(*rows))))
    else:
        def panel(key, body):
            return capture(text, rf"^ *Panel {key} *$\n{body}", "Panel " + key)
        pair = rf" +{num} +{num} *$"
        err = rf"^ +{se} +{se} *$"
        coefficient = rf"^ *Faced Plan Reassignment Default{pair}\n{err}"
        a = panel("A", rf"\s*?{coefficient}")
        b = panel("B", rf"\s*?{coefficient}")
        if len(re.findall(r"^ *Panel [AB] *$", text, re.MULTILINE)) != 2:
            raise ValueError("ambiguous December panels")
        before = text.split("Notes:", 1)[0].split("Panel B", 1)[1]
        interaction = capture(before, rf"^ *Faced Plan Reassignment Default{pair}\n *× Assigned Plan in Worst Quintile by Fit +{se} +{se} *$",
                              "December worst-fit interaction")
        controls = capture(text, rf"^ *Average Value for{pair}", "December controls")
        ordered = {}
        for i, key in enumerate(DEC):
            ordered[key] = {"panel_a_estimate": milli(a[i]), "panel_a_standard_error": milli(a[i + 2]),
                            "panel_b_main": milli(b[i]), "panel_b_main_standard_error": milli(b[i + 2]),
                            "panel_b_worst_fit_interaction": milli(interaction[i]),
                            "panel_b_worst_fit_interaction_standard_error": milli(interaction[i + 2]),
                            "control_average": milli(controls[i])}
    (sample,) = capture(text, r"^ *Observations +(\d{1,3}(?:,\d{3})+) *$", "sample size")
    return {"observations": int(sample.replace(",", "")), "outcomes_milli": ordered}


def extract(path: Path, pin: dict) -> dict:
    data = path.read_bytes()
    if len(data) != pin["bytes"] or hashlib.sha256(data).hexdigest() != pin["sha256"]:
        raise ValueError("author manuscript source mismatch")
    return {f"table_{i}": table(pdf_page(data, pin[f"table_{i}"]["pdf_page"]), i) for i in (2, 5)}


def overlap_band(moves: int, active: int, external: int) -> tuple[int, int]:
    if any(type(x) is not int for x in (moves, active, external)) or not (
            0 <= active <= moves and 0 <= external <= moves):
        raise ValueError("invalid cohort margins")
    return max(0, active + external - moves), min(active, external)


def route(population: int, moves: int, active: int, external: int, active_external: int) -> dict:
    lo, hi = overlap_band(moves, active, external)
    if type(population) is not int or type(active_external) is not int or not (
            population >= moves and lo <= active_external <= hi):
        raise ValueError("infeasible route")
    return {"stay_in_original_plan": population - moves,
            "active_same_owner_new_plan": active - active_external,
            "active_other_owner_new_plan": active_external,
            "passive_same_owner_new_plan": moves - active - external + active_external,
            "passive_other_owner_new_plan": external - active_external,
            "all_plan_moves": moves, "active_plan_moves": active, "other_owner_moves": external}


def render(source: dict, pin: dict) -> dict:
    jan, dec = source["table_2"], source["table_5"]
    if jan["observations"] != dec["observations"] or jan["observations"] <= 0:
        raise ValueError("inconsistent observation total")
    t, a, b, p = (jan["outcomes_milli"][key]["estimate"] for key in JAN)
    if not 0 < a <= t < 1000 or not 0 <= b <= a or p <= 0 or t != a + p:
        raise ValueError("printed January estimates do not have the expected partition")
    # Extremize a / (a + p) over each nearest-thousandth rounding interval.
    # Both opposite corners keep a + p fixed at the printed total, so also
    # satisfy the printed total's rounding interval under exact additivity.
    rounding_band = [str(Fraction(2 * a + sign, 2 * t)) for sign in (-1, 1)]
    e = t // 2
    lo, hi = overlap_band(t, a, e)
    return {"source_pin": pin, "source": source,
            "january_derived": {"active_to_total_switch_coefficient_ratio": str(Fraction(a, t)),
                                "passive_to_total_switch_coefficient_ratio": str(Fraction(p, t)),
                                "active_nonbenchmark_switch_coefficient_milli_difference": a - b,
                                "active_ratio_closure_nearest_rounding_and_exact_additivity": rounding_band,
                                "rounding_band_is_confidence_interval": False},
            "december_panel_b_worst_fit_point_sums_milli": {
                key: (v["panel_b_main"] + v["panel_b_worst_fit_interaction"])
                for key, v in dec["outcomes_milli"].items()},
            "synthetic_projection": {"population": 1000, "observed_owner_routing": False,
                                     "fixed_mid_owner_move_band_for_active_external": [lo, hi],
                                     "all_internal": route(1000, t, a, 0, 0),
                                     "all_external": route(1000, t, a, t, a),
                                     "mid_active_internal": route(1000, t, a, e, lo),
                                     "mid_active_external": route(1000, t, a, e, hi)},
            "boundaries": {"reestimates_regressions": False, "measures_issuer_exit": False,
                           "measures_voluntary_geographic_exit": False, "sets_simulation_defaults": False}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdf", type=Path, help="verify and extract the pinned author PDF; otherwise replay frozen rows")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    pin = json.loads((HERE / "source.json").read_text())
    source = extract(args.pdf, pin) if args.pdf else json.loads((HERE / "report.json").read_text())["source"]
    out = json.dumps(render(source, pin), indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(out)
    else:
        print(out, end="")


if __name__ == "__main__":
    main()
