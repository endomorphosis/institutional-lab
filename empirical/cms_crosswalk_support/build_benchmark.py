"""Aggregate CMS published nominal base crosswalk support without resolving overrides."""

import argparse
from collections import Counter, defaultdict
import csv
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from io import StringIO
import json
from pathlib import Path
import re


CSV_SOURCE = {
    "url": "https://data.healthcare.gov/datafile/py2026/plan_id_crosswalk_PUF.csv",
    "sha256": "bcbb4d945f565e604af22aeb88e572d684c9c387ee5a21f7b9fdbc01d72e188b",
    "bytes": 21053238,
}
DICTIONARY = {
    "url": "https://www.cms.gov/files/document/plan-id-crosswalk-datadictionary-py26.pdf",
    "sha256": "cf881549380fd764b7449911dfb3b80a5bba8e6367fa7ad1e5ea1359eda46c29",
    "bytes": 474787,
}
FIELDS = tuple(
    "State,DentalPlan,PlanID_2025,IssuerID_2025,MultistatePlan_2025,MetalLevel_2025,ChildAdultOnly_2025,"
    "FIPSCode,ZipCode,CrosswalkLevel,ReasonForCrosswalk,PlanID_2026,IssuerID_2026,MultistatePlan_2026,"
    "MetalLevel_2026,ChildAdultOnly_2026,AgeOffPlanID_2026,IssuerID_AgeOff2026,MultistatePlan_AgeOff2026,"
    "MetalLevel_AgeOff2026,ChildAdultOnly_AgeOff2026,ReasonForBronzeToSilverCrosswalk,SilverCSREligPlanID_2026,"
    "SilverCSREligIssuerID_2026".split(",")
)
NO_PLAN = "00000XX0000000"
NO_ISSUER = "00000"
CLASSES = ("same_plan", "different_plan_same_issuer", "different_issuer", "no_published_destination")
_COUNTY = re.compile(r"[0-9]{5}\Z")
_PLAN = re.compile(r"[A-Z0-9]{14}\Z")
_STATE = re.compile(r"[A-Z]{2}\Z")
_LEVELS = frozenset("012345")
_REASONS = frozenset([*map(str, range(9)), "10"])


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def _identity(plan, issuer, state):
    _check(_PLAN.fullmatch(plan) and _COUNTY.fullmatch(issuer) and issuer != NO_ISSUER
           and plan.startswith(issuer+state), "plan, issuer, and state strings do not agree")


def classify(state, old_plan, old_issuer, new_plan, new_issuer):
    """Nominal type determined by actual strings, not the reason code."""
    _check(_STATE.fullmatch(state) is not None, "invalid state code")
    _identity(old_plan, old_issuer, state)
    if new_plan == NO_PLAN or new_issuer == NO_ISSUER:
        _check(new_plan == NO_PLAN and new_issuer == NO_ISSUER, "partial no-destination sentinel")
        return "no_published_destination"
    _identity(new_plan, new_issuer, state)
    if old_plan == new_plan:
        return "same_plan"
    return "different_issuer" if old_issuer != new_issuer else "different_plan_same_issuer"


def _measure(n, d):
    if not d:
        return None
    v = Fraction(n, d)
    with localcontext() as ctx:
        ctx.prec = 40
        pct = Decimal(100*v.numerator) / Decimal(v.denominator)
        return {"fraction": str(v), "percent_rounded_8dp": f"{pct:.8f}"}


def _support_summary(supports):
    patterns = Counter("+".join(label for label in CLASSES if label in support) for support in supports.values())
    return {
        "old_plan_support_patterns": dict(patterns),
        "old_plan_keys_any_class": {label: sum(label in v for v in supports.values()) for label in CLASSES},
        "old_plan_keys_all_class": {label: sum(v == {label} for v in supports.values()) for label in CLASSES},
        "old_plan_keys_multiple_classes": sum(len(v) > 1 for v in supports.values()),
    }


def _issuer_support(classes, by_plan):
    rows = sum(classes.values())
    n = len(by_plan)
    low = sum(v == {"different_issuer"} for v in by_plan.values())
    high = sum("different_issuer" in v for v in by_plan.values())
    return {
        "uniform_published_row_count": classes["different_issuer"],
        "uniform_published_row_denominator": rows,
        "uniform_published_row_share": _measure(classes["different_issuer"], rows),
        "uniform_old_plan_denominator": n,
        "every_published_row_different_issuer": low,
        "at_least_one_published_row_different_issuer": high,
        "sharp_minimum_uniform_old_plan_share": _measure(low, n),
        "sharp_maximum_uniform_old_plan_share": _measure(high, n),
    }


def analyze(csv_bytes):
    """Parse source-shaped CSV bytes without assuming any household or geography weighting."""
    rd = csv.reader(StringIO(csv_bytes.decode("utf-8-sig"), newline=""), strict=True)
    _check(tuple(next(rd, ())) == FIELDS, "unexpected field header")
    indices = [FIELDS.index(name) for name in (
        "State", "DentalPlan", "PlanID_2025", "IssuerID_2025", "FIPSCode", "ZipCode", "CrosswalkLevel",
        "ReasonForCrosswalk", "PlanID_2026", "IssuerID_2026",
    )]
    groups = {
        label: {"classes": Counter(), "supports": defaultdict(set), "levels": Counter(),
                "reasons": defaultdict(Counter), "zip_rows": Counter(), "keys": set(), "county": set(),
                "state_classes": defaultdict(Counter)}
        for label in ("N", "Y")
    }
    restricted_zip_keys = []
    for i, row in enumerate(rd, 2):
        _check(len(row) == len(FIELDS), f"bad row width at line {i}")
        s, dental, prior, prior_i, fips, zipcode, lev, reason, new, new_i = (row[j] for j in indices)
        try:
            _check(dental in groups, "invalid dental flag")
            _check(_COUNTY.fullmatch(fips) and fips != "00000" and _COUNTY.fullmatch(zipcode),
                   "invalid published geographic strings")
            _check(lev in _LEVELS and reason in _REASONS, "unknown published level or reason code")
            label = classify(s, prior, prior_i, new, new_i)
            if dental == "N":
                _check((reason == "8") == (label == "different_issuer"),
                       "QHP code 8 does not match actual issuer change")
                _check((reason == "10") == (label == "no_published_destination"),
                       "QHP code 10 does not match no-destination sentinel pair")
            group = groups[dental]
            key = (s, prior)
            row_key = (s, prior, fips, zipcode)
            _check(row_key not in group["keys"], "duplicate published state/plan/FIPS/ZIP row")
            group["keys"].add(row_key)
            group["county"].add((s, fips))
            group["supports"][key].add(label)
            group["classes"][label] += 1
            group["state_classes"][s][label] += 1
            group["levels"][lev] += 1
            group["reasons"][reason][label] += 1
            if zipcode != "00000":
                group["zip_rows"][s, fips, zipcode, lev, reason, label] += 1
                restricted_zip_keys.append((dental, s, prior, fips))
        except ValueError as exc:
            raise ValueError(f"CSV line {i}: {exc}") from exc

    def one(dental):
        group = groups[dental]
        rows = sum(group["classes"].values())
        _check(rows > 0, "both nominal QHP and dental lines are required")
        named_zip = sum(group["zip_rows"].values())
        return {
            "rows": rows, "old_plan_keys": len(group["supports"]),
            "states": len({s for s, _ in group["supports"]}), "state_county_codes": len(group["county"]),
            "rows_by_class": {label: group["classes"][label] for label in CLASSES},
            "rows_by_reason_then_class": {reason: dict(counts) for reason, counts in group["reasons"].items()},
            **_support_summary(group["supports"]),
            "states_with_no_destination_rows": {
                state: {
                    "all_rows": sum(classes.values()),
                    "no_destination_rows": classes["no_published_destination"],
                    "old_plan_keys_with_no_destination": sum(
                        s == state and "no_published_destination" in support
                        for (s, _), support in group["supports"].items()
                    ),
                }
                for state, classes in sorted(group["state_classes"].items())
                if classes["no_published_destination"]
            },
            "geography": {
                "crosswalk_level_counts_as_printed": dict(group["levels"]),
                "zip_00000_rows": rows - named_zip, "specific_zip_rows": named_zip,
                "duplicate_exact_state_plan_fips_zip_rows": 0,
                "specific_zip_rows_also_having_same_plan_county_00000_row": sum(
                    d == dental and (s, plan, fips, "00000") in group["keys"]
                    for d, s, plan, fips in restricted_zip_keys
                ),
                "specific_zip_groups_as_published": [
                    {"state": s, "county_fips": fips, "zip": zip_code, "crosswalk_level": lev,
                     "reason_code": reason, "base_mapping_class": cls, "rows": count}
                    for (s, fips, zip_code, lev, reason, cls), count in sorted(group["zip_rows"].items())
                ],
            },
        }

    qhp, dental = one("N"), one("Y")
    qhp_group = groups["N"]
    qhp_non_il_classes = sum((counter for state, counter in qhp_group["state_classes"].items()
                              if state != "IL"), Counter())
    qhp_non_il_plans = {key: support for key, support in qhp_group["supports"].items() if key[0] != "IL"}
    return {
        "raw_rows_excluding_header": qhp["rows"] + dental["rows"],
        "old_plan_keys_shared_between_qhp_and_dental": len(groups["N"]["supports"].keys() & groups["Y"]["supports"].keys()),
        "qhp": qhp,
        "dental": dental,
        "qhp_different_issuer_support": _issuer_support(qhp_group["classes"], qhp_group["supports"]),
        "qhp_excluding_illinois_sensitivity": _issuer_support(qhp_non_il_classes, qhp_non_il_plans),
    }


def _verify(path, pin, label):
    raw = Path(path).read_bytes()
    _check(len(raw) == pin["bytes"] and sha256(raw).hexdigest() == pin["sha256"], f"{label} byte pin mismatch")
    return raw


def evaluate(csv_path, dictionary_path=None):
    raw = _verify(csv_path, CSV_SOURCE, "crosswalk CSV")
    if dictionary_path is not None:
        _verify(dictionary_path, DICTIONARY, "CMS dictionary")
    return {
        "schema": "cms-py26-nominal-crosswalk-support-v1",
        "pinned_sources": {"crosswalk_csv": CSV_SOURCE, "dictionary_pdf": DICTIONARY},
        "illinois_context_unpinned": {
            "cms_oep_faq": "https://www.cms.gov/files/document/2026-public-use-files-faqs.pdf#page=2",
            "state_exchange": "https://getcovered.illinois.gov/plans-and-cost/2026-plan-changes.html",
        },
        "scope": [
            "PY2026 nominal base mappings from 2025 plan to 2026 plan in the published Exchange PUF. "
            "QHP (DentalPlan=N) and stand-alone dental (DentalPlan=Y) are separate.",
            "Mapping classes compare actual base plan/issuer strings. No published destination requires "
            "both sentinel IDs. QHP code 8 and code 10 reconcile to different issuer and the sentinel, "
            "respectively, in this pinned file. Dictionary reason meanings are vintage-specific.",
            "Geographic rows retain the source county/ZIP strings and crosswalk level. ZIP 00000 means "
            "the published county row is not ZIP-split, not proof of exhaustive options or rule precedence. "
            "Age-off and bronze-to-silver CSR alternatives are outside scope.",
            "Select a listed old QHP plan key (state plus prior ID) uniformly, then hypothetically select "
            "any one of that key's published rows. The all/any endpoint shares are sharp only under this "
            "row-choice convention, not constraints on what an enrollee could select.",
            "For QHPs, all no-destination rows are Illinois rows and all Illinois rows have that sentinel. "
            "Illinois moved to its own platform; this federal PUF sentinel is not evidence of missing Illinois "
            "coverage or reenrollment. The exclusion sensitivity changes the denominator, not the numerator.",
            "A uniform published row weights plans by their number of published rows; neither this nor "
            "the uniform plan convention weights people or interprets an actual automatic enrollment. "
            "May not be read as a bound on households, issuer exits or effectuated coverage.",
        ],
        **analyze(raw),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("--verify-dictionary", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = json.dumps(evaluate(args.csv, args.verify_dictionary), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(data, end="")
    else:
        for source in (args.csv, args.verify_dictionary):
            if source is not None:
                same = args.output.resolve() == source.resolve() or (args.output.exists() and args.output.samefile(source))
                _check(not same, "output must not overwrite source file")
        args.output.write_text(data, encoding="utf-8")


if __name__ == "__main__":
    main()
