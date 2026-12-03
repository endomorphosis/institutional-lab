"""Replay pinned CMS state-level Open Enrollment files without re-estimating a default effect."""

import argparse
import csv
from dataclasses import dataclass, fields
from decimal import Decimal, localcontext
from fractions import Fraction
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import combinations
import json
from pathlib import Path
import re
from zipfile import ZipFile


HEALTHCARE = "HC.gov"
PLATFORMS = (HEALTHCARE, "SBE", "All")
STATES = frozenset(
    "AK AL AR AZ CA CO CT DC DE FL GA HI IA ID IL IN KS KY LA MA MD ME MI MN MO MS MT "
    "NC ND NE NH NJ NM NV NY OH OK OR PA RI SC SD TN TX UT VA VT WA WI WV WY".split()
)
CSV_FIELDS = ("State_Abrvtn", "Pltfrm", "Cnsmr", "New_Cnsmr", "Tot_Renrl", "Actv_Renrl",
              "Auto_Renrl", "Actv_Renrl_Sw", "Actv_Renrl_Nsw")
CMS = "https://www.cms.gov"
PINS = {
    2025: {
        "zip_bytes": 99029,
        "zip_sha256": "4538f7f8797b1957fe50fa8834fc5eb5c6816ea5ea5d0acf74e84bdbf563c5c3",
        "csv_member": "2025 OEP State-Level Public Use File.csv",
        "csv_bytes": 42310,
        "csv_sha256": "31b0f8adb82f019a96d37c1e1bf259a0682a06ddd86f3c42db196da442ae8107",
    },
    2026: {
        "zip_bytes": 140039,
        "zip_sha256": "11555f328f4df04f52b9c2c833bfb5710d50d48bbf45ef6c09d10274ef5cfefe",
        "csv_member": "2026 OEP State-Level PUF/2026 OEP State-Level Public Use File.csv",
        "csv_bytes": 44096,
        "csv_sha256": "7955da4de327b1268956de0a6c62cd920db10b5da20af1ba78fdf763467e9a26",
    },
}
_COUNT = re.compile(r"(?:0|[1-9][0-9]{0,2}(?:,[0-9]{3})*)\Z")


@dataclass(frozen=True)
class Counts:
    consumers: int
    new: int
    returning: int
    active: int
    automatic: int
    active_off_crosswalk: int | None
    active_same_or_crosswalk: int | None

    def __post_init__(self):
        for field in fields(self):
            value = getattr(self, field.name)
            if value is None and field.name.startswith("active_"):
                continue
            if type(value) is not int or value < 0:
                raise ValueError(f"invalid count for {field.name}")
        if self.consumers != self.new + self.returning:
            raise ValueError("Cnsmr must equal New_Cnsmr plus Tot_Renrl")
        if self.returning != self.active + self.automatic:
            raise ValueError("Tot_Renrl must equal Actv_Renrl plus Auto_Renrl")
        if (self.active_off_crosswalk is None) != (self.active_same_or_crosswalk is None):
            raise ValueError("partial active switching split")
        if (self.active_off_crosswalk is not None
                and self.active != self.active_off_crosswalk + self.active_same_or_crosswalk):
            raise ValueError("Actv_Renrl must equal Actv_Renrl_Sw plus Actv_Renrl_Nsw")

    def ratios(self):
        if not 0 < self.active <= self.returning or self.active_off_crosswalk is None:
            raise ValueError("unavailable or empty switching denominators")
        s = self.active_off_crosswalk
        return Fraction(self.active, self.returning), Fraction(s, self.active), Fraction(s, self.returning)

    def as_dict(self):
        return {field.name: getattr(self, field.name) for field in fields(self)}


def _parse_count(token, allow_nr):
    if allow_nr and token == "NR":
        return None
    if not _COUNT.fullmatch(token):
        raise ValueError(f"invalid CMS count token: {token!r}")
    return int(token.replace(",", ""))


def pool(rows):
    counts = list(rows)
    if not counts:
        raise ValueError("empty state pool")
    values = []
    for field in fields(Counts):
        parts = [getattr(row, field.name) for row in counts]
        values.append(None if None in parts else sum(parts))
    return Counts(*values)


def parse_csv(raw, year):
    """Read separately keyed jurisdiction and printed-total rows from one release."""
    if year not in PINS:
        raise ValueError("unsupported OEP year")
    reader = csv.reader(StringIO(raw.decode("utf-8-sig"), newline=""), strict=True)
    header = next(reader, [])
    width = 102 if year == 2025 else 108
    corrected = header if year == 2025 else header[:-1]
    if (len(header) != width or not corrected or "" in corrected or len(set(corrected)) != len(corrected)
            or (year == 2026 and header[-1] != "") or set(CSV_FIELDS) - set(corrected)):
        raise ValueError("unexpected release header")
    indices = [header.index(key) for key in CSV_FIELDS]
    states, totals, trailing = {}, {}, 0
    for line, row in enumerate(reader, start=2):
        if len(row) != width:
            raise ValueError(f"bad row width at line {line}")
        if year == 2026 and row[-1] != "":
            raise ValueError(f"nonempty unlabeled 2026 field at line {line}")
        if not any(row):
            trailing += 1
            continue
        if trailing:
            raise ValueError("nontrailing empty row")
        state, platform, *raw_counts = (row[i].strip() for i in indices)
        if state == "Total":
            if platform not in PLATFORMS or platform in totals:
                raise ValueError("invalid or duplicate platform total")
        elif state not in STATES or platform not in PLATFORMS[:2] or state in states:
            raise ValueError("invalid or duplicate state/platform")
        try:
            counts = Counts(*(_parse_count(token, index >= 5) for index, token in enumerate(raw_counts)))
        except ValueError as exc:
            raise ValueError(f"{state}/{platform}: {exc}") from exc
        if (counts.active_off_crosswalk is None) != (platform != HEALTHCARE):
            raise ValueError(f"{state}/{platform}: switching availability disagrees with platform")
        if state == "Total":
            totals[platform] = counts
        else:
            states[state] = platform, counts
    if set(states) != STATES or set(totals) != set(PLATFORMS):
        raise ValueError("incomplete set of state rows or printed totals")
    recomputed = {
        platform: pool(counts for state_platform, counts in states.values()
                       if platform == "All" or state_platform == platform)
        for platform in PLATFORMS
    }
    if recomputed != totals:
        raise ValueError("state sums do not reconcile to printed totals")
    return states, totals, trailing


def _decimal_percent(value):
    v = Fraction(value)
    with localcontext() as ctx:
        ctx.prec = 50
        return f"{Decimal(100 * v.numerator) / Decimal(v.denominator):.8f}"


def _measure(value, label="percent"):
    return {"fraction": str(value), label + "_rounded_8dp": _decimal_percent(value)}


def _profile(counts):
    a, q, m = counts.ratios()
    if a * q != m:
        raise ValueError("switch participation identity does not hold")
    return {
        "counts": counts.as_dict(),
        "active_among_returning": _measure(a),
        "off_crosswalk_among_active": _measure(q),
        "off_crosswalk_among_returning": _measure(m),
    }


def rank_reversals(state_counts):
    rates = {state: counts.ratios()[1:] for state, counts in state_counts.items()}
    out = {"strict_reversals": 0, "same_direction": 0, "ties_in_either_measure": 0, "all_pairs": 0}
    for left, right in combinations(rates.values(), 2):
        sign = (left[0] - right[0]) * (left[1] - right[1])
        out["all_pairs"] += 1
        out["strict_reversals" if sign < 0 else "same_direction" if sign > 0 else "ties_in_either_measure"] += 1
    return out


def decompose(old, new):
    """Average the two orderings of the exact pooled change in activation × off-crosswalk."""
    a0, q0, m0 = old.ratios()
    a1, q1, m1 = new.ratios()
    activation = (a1 - a0) * (q0 + q1) / 2
    conditional = (q1 - q0) * (a0 + a1) / 2
    change = m1 - m0
    if activation + conditional != change:
        raise ValueError("switch decomposition identity does not hold")
    return {
        "off_crosswalk_among_returning_change": _measure(change, "percentage_points"),
        "activation_contribution": _measure(activation, "percentage_points"),
        "conditional_off_crosswalk_contribution": _measure(conditional, "percentage_points"),
    }


def _load(path, year):
    pin = PINS[year]
    raw = Path(path).read_bytes()
    if len(raw) != pin["zip_bytes"] or sha256(raw).hexdigest() != pin["zip_sha256"]:
        raise ValueError(f"{year} ZIP byte pin mismatch")
    with ZipFile(BytesIO(raw)) as source:
        csvs = [member for member in source.namelist() if member.lower().endswith(".csv")]
        if csvs != [pin["csv_member"]]:
            raise ValueError(f"unexpected {year} CSV member")
        content = source.read(csvs[0])
    if len(content) != pin["csv_bytes"] or sha256(content).hexdigest() != pin["csv_sha256"]:
        raise ValueError(f"{year} CSV byte pin mismatch")
    return parse_csv(content, year)


def evaluate(zip_2025, zip_2026):
    years = (2025, 2026)
    releases = {year: _load(path, year) for year, path in zip(years, (zip_2025, zip_2026))}
    hc = {
        year: {state: counts for state, (platform, counts) in release[0].items() if platform == HEALTHCARE}
        for year, release in releases.items()
    }
    old, new = map(set, hc.values())
    matched = sorted(old & new)
    switched = {state: {"2025": releases[2025][0][state][0], "2026": releases[2026][0][state][0]}
                for state in sorted(STATES) if releases[2025][0][state][0] != releases[2026][0][state][0]}
    if len(old) != 31 or len(new) != 30 or len(matched) != 30 or switched != {"IL": {"2025": HEALTHCARE, "2026": "SBE"}}:
        raise ValueError("unexpected pinned HealthCare.gov state composition")
    matched_totals = {year: pool(hc[year][state] for state in matched) for year in years}
    return {
        "schema": "cms-oep-default-choice/v1",
        "sources": {
            str(year): {
                **PINS[year],
                "zip_url": f"{CMS}/files/zip/{year}-oep-state-level-public-use-file.zip",
                "definitions_url": f"{CMS}/files/document/{year}-public-use-files-definitions.pdf",
                "faq_url": f"{CMS}/files/document/{year}-public-use-files-faqs.pdf",
                "landing_url": (f"{CMS}/data-research/statistics-trends-reports/marketplace-products/"
                                f"{year}-marketplace-open-enrollment-period-public-use-files"),
                "hc_gov_oep": [f"{year-1}-11-01", f"{year}-01-15"],
            }
            for year in years
        },
        "scope": [
            "A returning selection is a CMS OEP QHP plan selection, not effectuated enrollment or every prior-enrolled person.",
            "Off-crosswalk is an active selection other than the CMS crosswalk. Automatic selections can include a "
            "suggested alternate with a different issuer; the benchmark does not count all issuer or plan changes.",
            "SBE switching NR is unavailable (null), not zero; printed platform totals are separate from state rows.",
            "The 2025 landing-page introduction and FAQ say 31 HealthCare.gov states; some landing bullets say 32. "
            "The CSV contains 31 distinct HealthCare.gov state rows plus its separate Total row.",
            "A shared state set does not link consumers or hold state composition fixed within the pooled totals. "
            "Reversals and the exact decomposition are descriptive, not estimates of a default effect.",
        ],
        "state_set": {"matched_hc_gov_states": matched, "hc_gov_2025_only": sorted(old - new),
                      "hc_gov_2026_only": sorted(new - old), "platform_transitions": switched},
        "platform_transition_counts": {
            state: {str(year): releases[year][0][state][1].as_dict() for year in years} for state in switched
        },
        "release_checks": {
            str(year): {
                "state_rows": len(states),
                "hc_gov_state_rows": len(hc[year]),
                "sbe_state_rows": len(states) - len(hc[year]),
                "trailing_empty_rows": trailing,
                "printed_totals_reconcile_in_all_available_count_fields": True,
                "printed_totals": {p: total.as_dict() for p, total in totals.items()},
                "all_hc_gov_state_sum": _profile(pool(hc[year].values())),
            }
            for year, (states, totals, trailing) in releases.items()
        },
        "matched_release": {
            str(year): {
                "pool": _profile(matched_totals[year]),
                "states": {state: _profile(hc[year][state]) for state in matched},
                "conditional_vs_marginal_rank_comparison": rank_reversals({s: hc[year][s] for s in matched}),
            }
            for year in years
        },
        "matched_pool_change": decompose(matched_totals[2025], matched_totals[2026]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip_2025", type=Path)
    parser.add_argument("zip_2026", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = json.dumps(evaluate(args.zip_2025, args.zip_2026), sort_keys=True, indent=2) + "\n"
    if args.output is None:
        print(result, end="")
    else:
        for source in (args.zip_2025, args.zip_2026):
            if (args.output.resolve() == source.resolve()
                    or (args.output.exists() and args.output.samefile(source))):
                raise ValueError("output must not overwrite a source archive")
        args.output.write_text(result, encoding="utf-8")


if __name__ == "__main__":
    main()
