"""Audit printed ED endpoints and exact aggregate accounting; no person records."""
from argparse import ArgumentParser
from datetime import date
from fractions import Fraction
from itertools import product
import json
from math import ceil, floor
from pathlib import Path
import re

from empirical.ohie_coverage.replay import extract_pdf, find, verify_phrase

HERE = Path(__file__).resolve().parent
NUM = r"-?\d+\.\d+"
PV = r"<?\d+\.\d+"
LABELS = {"all": "All Visits", "inpatient": "Inpatient visits", "outpatient": "Outpatient visits"}
COLUMNS = ("control_incidence_percent", "lottery_incidence_pp", "iv_incidence_pp",
           "incidence_p", "control_visits_per_person", "lottery_visits_per_person",
           "iv_visits_per_person", "visits_p", "lottery_incidence_se", "iv_incidence_se",
           "control_visits_sd", "lottery_visits_se", "iv_visits_se")


def frozen(name):
    return json.loads((HERE / name).read_bytes())


def extract(folder):
    pins = frozen("sources.json")
    main, supp = (extract_pdf(folder, n, pins[n]) for n in ("ed.pdf", "ed-supp.pdf"))
    verify_phrase(main[2], "March 10, 2008 to September 30, 2009")
    verify_phrase(main[2], "March 9, 2008 (just before the first notification")
    verify_phrase(main[2], "age, 15.6 months (standard deviation = 2.0 months)")
    verify_phrase(main[2], "through Medicaid coverage. In earlier work")
    full, sample = map(lambda t: int(t.replace(",", "")), find(
        main[7], r"\(N=([\d,]+)\); Panel B sample consists of individuals in Portland-area zip codes \(N=([\d,]+)\)"))
    zip_n, n = map(lambda t: int(t.replace(",", "")), find(
        supp[2], r"includes (\d+) zip codes \(Fig. S2\s+shows a map of the included zip codes\) and ([\d,]+) individuals"))
    threshold = int(find(supp[2], r"where this percent was (\d+)% or higher"))
    if n != sample:
        raise ValueError("main and supplement report different ED analytic sample sizes")
    verify_phrase(supp[2], "fifty-eight hospitals")
    verify_phrase(supp[2], "emergency department data only for")
    verify_phrase(supp[2], "probabilistically matched")
    verify_phrase(supp[4] + supp[5], "July 30, 2009")
    verify_phrase(supp[25], "ends on September 30, 2009")
    verify_phrase(supp[12], "publicly available data will not directly replicate")
    verify_phrase(supp[35], "Column 2 and 5 regressions do not control")
    s17_page = next(value for value in supp.values() if
                    "Observational Estimates of Effect of Insurance in Study Population" in value)
    totals = tuple(map(int, find(s17_page, r"^\s*Sample Size\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s*$")))
    if totals[:2] != (n, n) or totals[2] + totals[3] != n:
        raise ValueError("published analytic sample split does not reconcile")
    obs = {}
    raw, cuts, common = {}, {}, {}
    for key, label in LABELS.items():
        page = supp[17 if key == "all" else 19]
        prefix = r"\s+(\d+)\s+(" + NUM + ")" if key == "all" else ""
        pattern = rf"^\s*{label}{prefix}" + "".join(r"\s+(" + x + ")" for x in
            (NUM, NUM, NUM, PV, NUM, NUM, NUM, PV)) + r"[ \t]*\n" + (r"\s+\((" + NUM + r")\)") * 5 + r"[ \t]*$"
        vals = find(page, pattern)
        if key == "all":
            if int(vals[0]) != n:
                raise ValueError("Table S2 denominator mismatch")
            all_fs = vals[1]
            vals = vals[2:]
        obs[key] = dict(zip(COLUMNS, vals, strict=True))
        main_vals = find(main[8 if key == "all" else 9].replace("–", "-").replace("−", "-"),
            rf"^\s*{label}" + (r"\s+\d+" if key == "all" else "") +
            "".join(r"\s+(" + x + ")" for x in (NUM, NUM, PV, NUM, NUM, PV)) +
            r"[ \t]*\n" + (r"\s+\((" + NUM + r")\)") * 3 + r"[ \t]*$")
        shown = tuple(obs[key][k] for k in (COLUMNS[0], COLUMNS[2], COLUMNS[3],
            COLUMNS[4], COLUMNS[6], COLUMNS[7], COLUMNS[9], COLUMNS[10], COLUMNS[12]))
        if main_vals != shown:
            raise ValueError("main and supplement outcome columns disagree")
        cut_label = "All visits" if key == "all" else label
        cutrow = find(supp[26], rf"^\s*{cut_label}\s+({NUM})" + r"[ \t]+\d+(?:\.\d+)?" * 5 +
                      r"\s+(\d+)\s+(\d+)[ \t]*$")
        if cutrow[0] != obs[key][COLUMNS[0]]:
            raise ValueError("Table S8 incidence differs from main")
        cuts[key] = {"per_person_cap": int(cutrow[1]), "control_people_capped": int(cutrow[2])}
        visit_label = {"all": "All", "inpatient": "Inpatient Visit", "outpatient": "Outpatient Visit"}[key]
        raw[key] = int(find(supp[27], rf"^\s*{visit_label}\s+" +
                            r"\d+(?:\.\d+)?[ \t]+" * 8 + r"(\d+)[ \t]+\d+(?:\.\d+)?[ \t]*$"))
        sens_label = {"all": "All visits", "inpatient": "Inpatient", "outpatient": "Outpatient"}[key]
        v = find(supp[35], rf"^\s*{sens_label}" +
                 (r"[ \t]+(" + NUM + ")") * 6 + r"[ \t]*$")
        if (v[0], v[3]) != (obs[key][COLUMNS[1]], obs[key][COLUMNS[5]]):
            raise ValueError("Table S15 baseline does not match S2/S3")
        common[key] = {"lottery_incidence_pp": v[1], "lottery_visits_per_person": v[4]}
    fs = {}
    for k, label in (("ever_any", "On Medicaid at any point in the study period"),
                     ("ever_standard", "On OHP Standard at any point in the study period"),
                     ("at_end", "On Medicaid at the end of study period")):
        v = find(supp[25], rf"^\s*{label}\s+({NUM})\s+({NUM})[ \t]*\n\s+\(({NUM})\)[ \t]*$")
        fs[k] = dict(zip(("control_mean_percent", "lottery_pp", "se_pp"), v, strict=True))
    s3_fs = find(supp[19], r"first-stage equation \(2\) is (\d+\.\d+) percentage")
    return dict(sample={"ohie_individuals": full, "ed_individuals": n, "selected": totals[3],
                        "controls": totals[2], "zip_codes_at_lottery": zip_n,
                        "state_hospitals_used_for_proxy": 58, "ed_hospitals_observed": 12,
                        "proxy_threshold_percent": threshold},
                clocks={"baseline_start": "2007-01-01", "baseline_end": "2008-03-09",
                        "ed_start": "2008-03-10", "ed_end": "2009-09-30",
                        "main_ever_coverage_end": "2009-09-30",
                        "supplement_prose_ever_coverage_end": "2009-07-30",
                        "selected_mean_months_since_notice": "15.6", "selected_sd_months_since_notice": "2.0"},
                estimates=obs, no_outcome_baseline_itt=common, raw_control_visits=raw,
                cap_rules=cuts, first_stage={"table_S2_all_lottery_pp": all_fs,
                                             "table_S3_note_lottery_pp": s3_fs, "table_S7": fs})


def rounded_count(n, printed, *, percent=False):
    """Integer support given only a conventionally rounded displayed mean."""
    step = Fraction(1, 10 ** len(printed.partition(".")[2]))
    v = Fraction(printed)
    scale = 100 if percent else 1
    return (ceil(n * (v - step / 2) / scale), floor(n * (v + step / 2) / scale))


def overlap_support(n, intervals):
    """Sharp relative to the three rounded binary margins alone."""
    feasible = [ip + op - a for a, ip, op in product(
        *(range(lo, hi + 1) for lo, hi in intervals))
        if max(ip, op) <= a <= min(n, ip + op)]
    if not feasible:
        raise ValueError("infeasible binary margins")
    return min(feasible), max(feasible)


def signed_rounding_residual(all_visits, ip, op):
    """All minus the two parts, in thousandths; not sampling uncertainty."""
    center = 1000 * (Fraction(all_visits) - Fraction(ip) - Fraction(op))
    radius = sum(Fraction(500, 10 ** len(v.partition(".")[2])) for v in (all_visits, ip, op))
    return {"center_thousandths": str(center),
            "rounding_support_thousandths": [str(center - radius), str(center + radius)],
            "zero_compatible": abs(center) <= radius}


def make_report(o):
    n = o["sample"]["controls"]
    e = o["estimates"]
    keys = ("all", "inpatient", "outpatient")
    raw = o["raw_control_visits"]
    if raw["all"] != raw["inpatient"] + raw["outpatient"]:
        raise ValueError("S9 raw encounter counts must partition")
    ranges = {k: rounded_count(n, e[k][COLUMNS[0]], percent=True) for k in keys}
    overlaps = overlap_support(n, tuple(ranges[k] for k in keys))
    effective = {k: rounded_count(n, e[k][COLUMNS[4]]) for k in keys}
    lost = {k: (raw[k] - effective[k][1], raw[k] - effective[k][0]) for k in keys}
    if any(v[0] < 0 for v in lost.values()):
        raise ValueError("capping cannot increase the measured control visit count")
    r = {name: signed_rounding_residual(*(e[k][col] for k in keys)) for name, col in
         (("control", COLUMNS[4]), ("baseline_lottery", COLUMNS[5]), ("baseline_iv", COLUMNS[6]))}
    c = o["no_outcome_baseline_itt"]
    r["lottery_common_covariates"] = signed_rounding_residual(*(c[k]["lottery_visits_per_person"] for k in keys))
    binary = signed_rounding_residual(*(c[k]["lottery_incidence_pp"] for k in keys))
    # Reverse the residual because overlap = inpatient + outpatient - any.
    lo, hi = map(Fraction, binary["rounding_support_thousandths"])
    a = o["clocks"]
    return dict(observed=o, derived={
        "ed_calendar_days_inclusive": (date.fromisoformat(a["ed_end"]) -
                                       date.fromisoformat(a["ed_start"])).days + 1,
        "ohie_outside_ed_analysis": o["sample"]["ohie_individuals"] - o["sample"]["ed_individuals"],
        "persons_with_any_visit_ranges_from_rounded_control_margins": ranges,
        "persons_with_both_types_range_from_rounded_control_margins": overlaps,
        "trimmed_control_encounter_totals_from_printed_means": effective,
        "raw_minus_trimmed_control_count_ranges": lost,
        "trimmed_count_all_minus_parts": r,
        "itt_binary_both_types_pp_rounding_only_common_design": [str(-hi / 1000), str(-lo / 1000)],
    }, claims={
        "designation": "external empirical validation targets; no simulator defaults changed",
        "causal_scope": "assignment ITT; coverage IV local to compliers under identification assumptions",
        "count_scope": "raw recorded visit accounting distinct from outcome-specific capped counts",
        "prohibited_transport": ["statewide ED rates", "appointment completion or waits", "queue capacity",
                                 "clinical welfare", "regime ranking", "coverage-clock discrepancy resolution"],
    })


def canonical(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    parser.add_argument("--write", action="store_true", help="regenerate frozen observations and report from pinned originals")
    args = parser.parse_args()
    if args.write and args.source_dir is None:
        parser.error("--write requires --source-dir")
    observed = extract(args.source_dir) if args.source_dir else frozen("observed.json")
    report = make_report(observed)
    if args.write:
        (HERE / "observed.json").write_bytes(canonical(observed))
        (HERE / "report.json").write_bytes(canonical(report))
    elif ((HERE / "observed.json").read_bytes() != canonical(observed) or
          (HERE / "report.json").read_bytes() != canonical(report)):
        raise SystemExit("frozen Oregon ED outputs differ")
    print(canonical(report).decode(), end="")


if __name__ == "__main__":
    main()
