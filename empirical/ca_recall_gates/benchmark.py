"""Reconcile historical California recall petition and ballot counts separately."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess

MANIFEST = Path(__file__).with_name("sources.json")
MANIFEST_SHA256 = "5fed8dcf22c3e17930d4a91152c8c6d84284cd7f063b36988dfc7e7fbfd93632"
FILES = ("pre", "post", "base", "vote")
COUNT = r"(?:0|[1-9][0-9]{0,2}(?:,[0-9]{3})*)"
LABEL = r"[A-Za-z]+(?: [A-Za-z]+)*"
TOTAL = "statewide_total"
STATE_RATE, COUNTY_RATE, COUNTIES_REQUIRED = Fraction(12, 100), Fraction(1, 100), 5
SIGNATURE_FIELDS = ("received", "verified", "invalid", "valid_before_withdrawals")
POST_FIELDS = ("withdrawn", "final_valid")


def _pin(path, digest, size=None):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest or (size is not None and len(raw) != size):
        raise ValueError(f"source byte pin mismatch: {path.name}")
    return raw


def _num(token):
    if re.fullmatch(COUNT, token) is None:
        raise ValueError(f"unexpected printed count: {token!r}")
    return int(token.replace(",", ""))


def _field_count(number):
    if type(number) is not int or number < 0:
        raise ValueError("expected nonnegative integer")
    return number


def _unique(rows, name, values):
    if name in rows:
        raise ValueError(f"duplicate county or state total: {name}")
    rows[name] = values


def _row_coverage(rows):
    if len(rows) != 59 or TOTAL not in rows:
        raise ValueError("expected exactly 58 county rows and statewide total")


def _sum_to_state(rows, fields):
    _row_coverage(rows)
    for field in fields:
        if sum(r[field] for name, r in rows.items() if name != TOTAL) != rows[TOTAL][field]:
            raise ValueError(f"county sums differ from printed statewide total: {field}")


def parse_signatures(text, post):
    """Parse one official numeric row per county, preserving published totals."""
    expected = "FINAL REPORT WITH WITHDRAWN SIGNATURES REMOVED" if post else "CUMULATIVE STATEWIDE SUMMARY"
    if expected not in text:
        raise ValueError("unexpected petition report title")
    fields = SIGNATURE_FIELDS + (POST_FIELDS if post else ())
    row = (rf"^[ \t]*({LABEL}|CUMULATIVE TOTAL:)[ \t]+"
           + rf"({COUNT})[ \t]+"*4 + r"([0-9]{1,3}\.[0-9]{2}%)"
           + (rf"[ \t]+({COUNT})[ \t]+({COUNT})" if post else "") + r"[ \t]*$")
    rows = {}
    for match in re.finditer(row, text.replace("\f", "\n"), re.M):
        label, *tokens = match.groups()
        name = TOTAL if label.rstrip(":") == "CUMULATIVE TOTAL" else label.casefold()
        numbers = list(map(_num, tokens[:4]+tokens[5:]))
        value = dict(zip(fields, numbers, strict=True))
        value["printed_valid_percent"] = tokens[4]
        if (value["verified"] > value["received"]
                or value["verified"]-value["invalid"] != value["valid_before_withdrawals"]
                or post and value["valid_before_withdrawals"]-value["withdrawn"] != value["final_valid"]):
            raise ValueError(f"signature accounting not satisfied: {name}")
        _unique(rows, name, value)
    _sum_to_state(rows, fields)
    printed = re.findall(rf"^100%\s*=\s*({COUNT})\*\*", text, flags=re.M)
    if len(printed) != 1:
        raise ValueError("missing or duplicate printed statewide success threshold")
    return rows, _num(printed[0])


def parse_election(text, fields, heading):
    if heading not in text:
        raise ValueError("unexpected election excerpt heading")
    rows = {}
    for label, left, right in re.findall(rf"^[ \t]*({LABEL})[ \t]+({COUNT})[ \t]+({COUNT})[ \t]*$",
                                         text.replace("\f", "\n"), flags=re.M):
        name = TOTAL if label == "State Totals" else label.casefold()
        _unique(rows, name, dict(zip(fields, (_num(left), _num(right)), strict=True)))
    _sum_to_state(rows, fields)
    return rows


def ceil_fraction(n, rate):
    number = _field_count(n)*rate
    return -(-number.numerator//number.denominator)


def geographic_witness(final_counts, local_thresholds, counties_required):
    """Sharp deletion count in a static geographic gate, with one constructive witness."""
    if final_counts.keys() != local_thresholds.keys() or _field_count(counties_required) < 1:
        raise ValueError("county keys must match and required counties must be positive")
    if any(_field_count(v) < 1 for v in local_thresholds.values()):
        raise ValueError("local thresholds must be positive")
    passing = [(v-local_thresholds[c]+1, c) for c, v in final_counts.items()
               if _field_count(v) >= local_thresholds[c]]
    failed_needed = max(0, len(passing)-counties_required+1)
    chosen = sorted(passing)[:failed_needed]
    drops = {c: cost for cost, c in chosen}
    remainder = {c: v-drops.get(c, 0) for c, v in final_counts.items()}
    survivors = [c for c in sorted(remainder) if remainder[c] >= local_thresholds[c]]
    if len(survivors) != len(passing)-failed_needed or len(survivors) >= counties_required:
        raise ArithmeticError("geographic witness did not meet the failure condition")
    return {
        "minimum_additional_deletions_to_fail_geographic_gate": sum(drops.values()),
        "number_of_passing_counties_to_break": failed_needed,
        "hypothetical_deletions_by_county": drops,
        "still_passing_counties_after_witness": survivors,
        "signature_total_after_witness": sum(remainder.values()),
    }


def _state_witness(final, thresholds, statewide_min):
    initial = sum(final.values())
    required = max(0, initial-statewide_min+1)
    # Prefer a witness that keeps every currently passing county above its floor, when feasible.
    budget = {c: max(0, v-thresholds[c]) for c, v in final.items()}
    if sum(budget.values()) < required:
        budget = final
    deletions = {}
    need = required
    for c in sorted(budget, key=lambda k: (-budget[k], k)):
        take = min(budget[c], need)
        if take:
            deletions[c] = take
        need -= take
        if not need:
            break
    if need or initial-required >= statewide_min:
        raise ArithmeticError("statewide witness did not meet the failure condition")
    return {
        "minimum_additional_deletions_to_fail_statewide_gate": required,
        "hypothetical_deletions_by_county": deletions,
        "signature_total_after_witness": initial-required,
        "counties_still_passing_local_gate": sum(
            v-deletions.get(c, 0) >= thresholds[c] for c, v in final.items()
        ),
    }


def reconstruct(tables):
    pre, pre_printed = parse_signatures(tables["pre"], False)
    post, post_printed = parse_signatures(tables["post"], True)
    base = parse_election(tables["base"], ("newsom_votes", "cox_votes"), "Governor")
    vote = parse_election(tables["vote"], ("yes", "no"), "Recall Question")
    if not (pre.keys() == post.keys() == base.keys() == vote.keys()):
        raise ValueError("county labels do not match across all official tables")
    for name in pre:
        if any(pre[name][f] != post[name][f] for f in (*SIGNATURE_FIELDS, "printed_valid_percent")):
            raise ValueError(f"pre/post tables differ before the recorded withdrawals: {name}")
    statewide_n = sum(base[TOTAL].values())
    statewide_min = ceil_fraction(statewide_n, STATE_RATE)
    if pre_printed != statewide_min or post_printed != statewide_min:
        raise ValueError("computed statewide threshold disagrees with printed threshold")
    counties = sorted(k for k in post if k != TOTAL)
    local = {c: ceil_fraction(sum(base[c].values()), COUNTY_RATE) for c in counties}
    final = {c: post[c]["final_valid"] for c in counties}
    signatures = post[TOTAL]["final_valid"]
    geographic_w = geographic_witness(final, local, COUNTIES_REQUIRED)
    statewide_w = _state_witness(final, local, statewide_min)
    votes = vote[TOTAL]
    yes, no = votes["yes"], votes["no"]
    cast = yes+no
    fixed = cast//2+1
    return {
        "petition_stage": {
            "historical_state_rate": str(STATE_RATE),
            "historical_county_rate": str(COUNTY_RATE),
            "minimum_counties_at_or_above_local_threshold": COUNTIES_REQUIRED,
            "statewide_2018_governor_vote_denominator": statewide_n,
            "statewide_2018_candidate_counts": base[TOTAL],
            "statewide_pre_withdrawal_table": pre[TOTAL],
            "statewide_post_withdrawal_table": post[TOTAL],
            "statewide_minimum_verified_equal_to_both_printed_thresholds": statewide_min,
            "statewide_signature_surplus": signatures-statewide_min,
            "counties_reporting_withdrawals": sum(post[c]["withdrawn"] > 0 for c in counties),
            "counties_meeting_local_threshold": sum(final[c] >= local[c] for c in counties),
            "meets_statewide_gate": signatures >= statewide_min,
            "meets_geographic_gate": sum(final[c] >= local[c] for c in counties) >= COUNTIES_REQUIRED,
            "statewide_gate_failure_witness": statewide_w,
            "geographic_gate_failure_witness": {
                **geographic_w,
                "still_meets_statewide_gate": geographic_w["signature_total_after_witness"] >= statewide_min,
            },
            "by_county": {
                c: {
                    "governor_2018_candidate_counts": base[c],
                    "printed_signature_counts_before_and_after_withdrawal": post[c],
                    "local_qualifying_threshold": local[c],
                    "local_qualifies": final[c] >= local[c],
                    "additional_deletions_to_break_local_gate": max(0, final[c]-local[c]+1),
                } for c in counties
            },
        },
        "certified_removal_question": {
            "statewide_yes": yes, "statewide_no": no, "statewide_yes_and_no_total": cast,
            "statewide_yes_share_of_yes_and_no": str(Fraction(yes, cast)),
            "strict_yes_majority_for_this_observed_total": fixed,
            "yes_shortfall_at_fixed_yes_no_total": max(0, fixed-yes),
            "yes_meets_statewide_strict_majority": yes >= fixed,
            "yes_majority_counties_descriptive_only": sum(vote[c]["yes"] > vote[c]["no"] for c in counties),
            "by_county_yes_and_no": {c: vote[c] for c in counties},
        },
    }


def _extract(directory, receipts):
    texts = {}
    for name in FILES:
        r = receipts[name]
        raw = _pin(directory / f"{name}.pdf", r["sha256"], r["bytes"])
        first, last = map(str, r["physical_pdf_pages"])
        txt = subprocess.run(["pdftotext", "-f", first, "-l", last, "-layout", "-", "-"],
                             input=raw, capture_output=True, check=True).stdout
        texts[name] = txt.decode("utf-8")
    return texts


def build(source_dir):
    manifest = json.loads(_pin(MANIFEST, MANIFEST_SHA256))
    return {
        "schema": "institutional-lab/ca-2021-recall-gates-v1",
        "sources": manifest,
        "normalized_source_manifest_sha256": MANIFEST_SHA256,
        **reconstruct(_extract(Path(source_dir), manifest["pdf_sources"])),
        "scope": [
            "Historical case-specific calculation from California Secretary of State reports and 2021 FAQ, "
            "not current legal interpretation. Petition totals and geographic gates are signature accounting.",
            "Deletion witnesses change only hypothetical final valid-signature counts. The geographic "
            "minimum sums the least costs to move enough qualifying counties just below their floors. "
            "Neither witness is a behavioral or historical alternative.",
            "The statewide recall question is a separate certified ballot count; Yes and No votes set this "
            "denominator, not registered voters, petition signers or replacement-candidate votes. The county-majority "
            "count is descriptive and is not a removal requirement.",
            "The fixed-total Yes shortfall is arithmetic, not a prediction under turnout or ballot changes. "
            "No signer-to-voter linkage, legitimacy metric, coercion, or causal regime inference.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_dir", type=Path, help="directory containing pre.pdf, post.pdf, base.pdf, vote.pdf")
    parser.add_argument("--output", type=Path, help="write a new file instead of stdout")
    args = parser.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        parser.error("refusing to overwrite an existing file")
    text = json.dumps(build(args.source_dir), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(text)


if __name__ == "__main__":
    main()
