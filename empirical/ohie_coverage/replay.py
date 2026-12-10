"""Oregon Medicaid lottery: typed replay of two administrative analyses.

This replays printed aggregates and point estimates, not participant data
or a re-estimation of the studies. With no source dir it uses frozen facts.
"""
from argparse import ArgumentParser
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
FULL_ROWS = (
    (1, "Ever on Medicaid", "ever_medicaid", "fraction_of_individuals"),
    (2, "Ever on OHP Standard", "ever_standard", "fraction_of_individuals"),
    (3, "# of months on Medicaid", "months_medicaid", "months_per_individual"),
    (4, "On Medicaid, end of study period", "at_end_medicaid", "fraction_of_individuals"),
)
HORIZONS = (30, 90, 180, 270, 365)
DEC = r"\d+\.\d+"


def read_json(name):
    return json.loads((HERE / name).read_bytes())


def extract_pdf(folder, file, pin):
    path = folder / file
    body = path.read_bytes()
    if len(body) != pin["bytes"] or sha256(body).hexdigest() != pin["sha256"]:
        raise ValueError(f"{file}: source bytes differ from the pin")
    layout = subprocess.run(["pdftotext", "-layout", str(path), "-"],
                            check=True, capture_output=True, text=True).stdout.split("\f")
    if len(layout) < max(pin["pdf_pages"]):
        raise ValueError(f"{file}: pinned page does not exist")
    return {i: layout[i - 1] for i in pin["pdf_pages"]}


def find(text, pattern):
    hits = re.findall(pattern, text, re.MULTILINE)
    if len(hits) != 1:
        raise ValueError(f"expected a unique match for {pattern}, found {len(hits)}")
    return hits[0]


def verify_phrase(text, phrase):
    if phrase not in " ".join(text.split()):
        raise ValueError(f"missing marked phrase: {phrase}")


def integer(text):
    return int(text.replace(",", ""))


def extract_qje(pages):
    p7, p8, p14, p22, p23, p24 = (pages[i] for i in (7, 8, 14, 22, 23, 24))
    reg = integer(find(p7, r"A total of ([\d,]+) individuals were placed"))
    s, h = find(p7, r"In total, ([\d,]+) individuals—representing ([\d,]+)")
    n, nh, win, lose = find(p14, r"population down to ([\d,]+) individuals \(representing ([\d,]+)"
                           r"\s+households\)\. Of these, ([\d,]+) individuals were selected by the"
                           r"\s+lottery and the remaining ([\d,]+) individuals are controls")
    deadline = int(find(p8, r"paperwork within (\d+) days"))
    verify_phrase(p8, "after the state mailed them an application")
    verify_phrase(p8, "about half of those who sent back applications")
    verify_phrase(p8, "recertified their eligibility status every six months")
    enrolled = int(find(p8, r"About (\d+)% of selected individuals successfully en-"))
    returned = int(find(p8, r"only about (\d+)%"))
    verify_phrase(p22, "both OHP Standard and")
    verify_phrase(p24, "attenuates as enrolled indi-")
    verify_phrase(p23, "September 30, 2009")
    verify_phrase(p23, "For the second-stage outcomes that we analyze in the")
    counts = find(p23, r"^\s*N\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s*$")
    if integer(counts[0]) != integer(n):
        raise ValueError("the Table III full-sample count differs from the text")
    rows = {}
    for ix, label, name, unit in FULL_ROWS:
        # Keep the first two columns of the three paired sample columns.
        nums = (r"\s+(" + DEC + r")") * 6
        ses = (r"\s+\((" + DEC + r")\)") * 3
        pattern = rf"^\({ix}\)\s+{re.escape(label)}{nums}[ \t]*\n{ses}[ \t]*$"
        vals = find(p23, pattern)
        rows[name] = dict(control_mean=vals[0], lottery_coefficient=vals[1],
                          standard_error=vals[6], unit=unit)
    return dict(
        raw_registrants=reg, raw_selected_individuals=integer(s), raw_selected_households=integer(h),
        study_individuals=integer(n), study_households=integer(nh),
        study_selected=integer(win), study_controls=integer(lose),
        application_deadline_days_from_mailing=deadline, standard_recertification_months=6,
        approximately_percent_selected_returned_application=returned,
        approximately_percent_selected_enrolled_standard=enrolled,
        study_end="2009-09-30", rows=rows,
    )


def extract_woodwork(pages):
    verify_phrase(pages[10], "weekday after the enrollment form was sent")
    p15 = " ".join(pages[15].split())
    people, household_base = find(
        p15, r"leaves us with the ([\d,]+) individuals.*?Finkelstein et al\."
             r"\s*\(2012\)\. These individuals represent ([\d,]+) households")
    geocoded = find(p15, r"restrict our analysis to the ([\d,]+) \(80\.3%\)")
    outliers = find(p15, r"geocoded\. We exclude ([\d,]+) of these households")
    final = find(p15, r"final analysis sample consists of ([\d,]+) households")
    verify_phrase(pages[20], "no longer statistically significant")
    p2, p3 = pages[34], pages[35]
    verify_phrase(p3, "child and reservation list adult Medicaid enrollment")
    verify_phrase(p3, "number of children or adults enrolled in Medicaid at the specified number of days")
    n2, n3 = (integer(find(p, r"N=([\d,]+)\. Notes:")) for p in (p2, p3))
    if n2 != n3 or n3 != integer(final) or integer(geocoded) - integer(outliers) != n3:
        raise ValueError("household analysis pages disagree on population")
    rows = {}
    names = ("child_control_mean", "child_lottery_coefficient", "adult_lottery_coefficient",
             "reported_child_adult_ratio", "child_standard_error", "adult_standard_error")
    cells = (r"[ \t]+(" + DEC + r")") * 4 + r"[ \t]*\n" + (r"[ \t]+\((" + DEC + r")\)") * 2
    for day in HORIZONS:
        rows[str(day)] = dict(zip(names, find(p3, rf"^{day} days after adult eligibility{cells}[ \t]*$")))
    if dict(zip(names, find(p2, rf"^Number Enrolled{cells}[ \t]*$"))) != rows["90"]:
        raise ValueError("same 90-day count outcome differs across Tables 2 and 3")
    return dict(study_households=n3, unit="enrolled_members_per_household",
                anchor="weekday_after_forms_sent_for_adult_draw", rows=rows,
                referenced_first_year_individuals=integer(people),
                household_frame_before_geocoding=integer(household_base),
                geocoded_households=integer(geocoded), outlier_households=integer(outliers))


def extract(folder):
    pins = read_json("sources.json")
    return {
        "qje": extract_qje(extract_pdf(folder, "qje.pdf", pins["qje.pdf"])),
        "woodwork": extract_woodwork(extract_pdf(folder, "woodwork-mit.pdf", pins["woodwork-mit.pdf"])),
    }


def ratio_envelope(child, adult, reported):
    """Check intersection of independent nearest-.001 rounding envelopes."""
    half = Fraction(1, 2000)
    child, adult, reported = map(Fraction, (child, adult, reported))
    if min(child, adult) <= half or reported < half:
        raise ValueError("ratio requires positive printed inputs beyond rounding error")
    lo, hi = (child - half) / (adult + half), (child + half) / (adult - half)
    inner_lo, inner_hi = max(lo, reported - half), min(hi, reported + half)
    return dict(implied_low=str(lo), implied_high=str(hi),
                reported_low=str(reported - half), reported_high=str(reported + half),
                interior_overlap=inner_lo < inner_hi)


def report(observed):
    q, w = observed["qje"], observed["woodwork"]
    if q["study_selected"] + q["study_controls"] != q["study_individuals"]:
        raise ValueError("study counts do not close")
    if w["unit"] != "enrolled_members_per_household" or set(w["rows"]) != set(map(str, HORIZONS)):
        raise ValueError("unexpected household unit or horizon grid")
    if not (w["study_households"] == w["geocoded_households"] - w["outlier_households"]
            <= w["geocoded_households"] <= w["household_frame_before_geocoding"]):
        raise ValueError("household sample pipeline does not close")
    if w["referenced_first_year_individuals"] != q["study_individuals"]:
        raise ValueError("the cited underlying individual figure differs from the earlier study")
    outside_selected = q["raw_selected_individuals"] - q["study_selected"]
    outside_unselected = (q["raw_registrants"] - q["raw_selected_individuals"]
                          - q["study_controls"])
    if min(outside_selected, outside_unselected) < 0:
        raise ValueError("study counts exceed lottery population")
    adult = q["rows"]
    ever, end = adult["ever_medicaid"], adult["at_end_medicaid"]
    if ever["unit"] != end["unit"] or ever["unit"] != "fraction_of_individuals":
        raise ValueError("ever and endpoint must be on the same adult probability scale")
    differences = {k: str(Decimal(ever[k]) - Decimal(end[k]))
                   for k in ("control_mean", "lottery_coefficient")}
    ratios = {day: ratio_envelope(*(r[k] for k in (
                "child_lottery_coefficient", "adult_lottery_coefficient",
                "reported_child_adult_ratio"))) for day, r in w["rows"].items()}
    row90, row365 = w["rows"]["90"], w["rows"]["365"]
    return {
        "observed": observed,
        "raw_minus_study_individuals": {
            "selected": outside_selected, "unselected": outside_unselected,
            "total": outside_selected + outside_unselected,
        },
        "same_full_sample_ever_minus_end": differences,
        "reported_household_base_count_difference":
            q["study_households"] - w["household_frame_before_geocoding"],
        "household_frame_linked_by_public_counts": False,
        "woodwork_90_minus_365_printed_coefficients": {
            k: str(Decimal(row90[k]) - Decimal(row365[k]))
            for k in ("child_lottery_coefficient", "adult_lottery_coefficient")
        },
        "woodwork_reported_ratio_rounding_compatibility": ratios,
        "scope": "printed lottery-assignment enrollment effects, not retention or service receipt",
    }


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--source-dir", type=Path)
    args = parser.parse_args()
    observed = read_json("observed.json")
    if args.source_dir is not None and extract(args.source_dir) != observed:
        raise ValueError("PDF extraction disagrees with frozen observations")
    print(json.dumps(report(observed), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
