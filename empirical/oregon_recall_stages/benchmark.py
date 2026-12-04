"""Historical Oregon recall stages from a bounded official-source transcription."""

import argparse
from datetime import date
from fractions import Fraction
from hashlib import sha256
import json
import re
import subprocess
from pathlib import Path

SOURCES = Path(__file__).with_name("sources.json")
SOURCE_SHA256 = "db26846ced9e05c766628d9771931540318c9101596af1d04c2e23b620a1aafd"


def _count(value):
    if type(value) is not int or value < 0:
        raise ValueError("expected nonnegative integer count")
    return value


def _day(value):
    result = date.fromisoformat(value)
    if result.isoformat() != value:
        raise ValueError("expected canonical ISO calendar date")
    return result


def threshold(votes, share):
    votes = _count(votes)
    if type(share) not in (str, int, Fraction):
        raise ValueError("threshold share must be exact")
    share = Fraction(share)
    if not 0 < share <= 1 or not votes:
        raise ValueError("positive denominator and share in (0,1] required")
    result = votes * share
    minimum = -(-result.numerator // result.denominator)
    return {"unrounded_product": str(result), "minimum_valid_signatures": minimum}


def recall_vote(row, returned):
    returned = _count(returned)
    yes, no, valid, under, over, writein = (
        _count(row[k]) for k in ("yes", "no", "cast", "undervotes", "overvotes", "unresolved_writeins")
    )
    if valid <= 0 or yes + no != valid or valid + under + over + writein != returned:
        raise ValueError("recall ballot and question denominators disagree")
    remainder = returned - valid
    hypothetical_margin = yes - (no + remainder)
    return {
        **row,
        "valid_yes_or_no_votes": valid,
        "yes_share_of_valid_yes_or_no": str(Fraction(yes, valid)),
        "yes_minus_no": yes - no,
        "strict_yes_majority": yes > no,
        "yes_minus_minimum_strict_majority_of_valid_yes_or_no": yes - (valid // 2 + 1),
        "hypothetical_non_yes_on_all_other_returned_ballots": {
            "returned_without_valid_yes_no": remainder,
            "no_after_assigning_all_remainder_to_no": no + remainder,
            "yes_margin": hypothetical_margin,
            "strict_yes_majority": hypothetical_margin > 0,
        },
    }


def summarize(document):
    if document["schema"] != "institutional-lab/oregon-recall-normalized-observations/v1":
        raise ValueError("unexpected evidence schema")
    sources = document["sources"]
    facts = {key: row["facts"] for key, row in sources.items()}
    state = facts["state_petition"]
    abstract = facts["state_vote_basis_certified_abstract"]
    blue_book = facts["state_vote_basis_blue_book"]
    threshold_rate = facts["state_threshold_rate"]["rate"]
    if abstract["election_year"] != blue_book["election_year"] or len(abstract["column_totals"]) != 6:
        raise ValueError("unexpected statewide vote-basis records")
    abstract_votes = sum(_count(x) for x in abstract["column_totals"].values())
    blue_votes = _count(blue_book["governor_votes"])
    sig = threshold(abstract_votes, threshold_rate)
    blue = threshold(blue_votes, threshold_rate)
    if state["published_min_valid_signatures"] != sig["minimum_valid_signatures"]:
        raise ValueError("derived threshold disagrees with published minimum")
    filed, due, closed = (_day(state[key]) for key in (
        "prospective_filing", "signature_submission_deadline", "official_closure",
    ))
    if (not filed < due <= closed or state["circulation_approved"] is not False
            or state["verified_signature_count"] is not None or state["recall_vote_held"] is not False):
        raise ValueError("unexpected statewide procedural record")

    june = facts["city_recall_canvass"]
    returned, registered = _count(june["returned_ballots"]), _count(june["registered_voters"])
    if not 0 < returned <= registered or len(june["contests"]) != 4:
        raise ValueError("unexpected city recall counts")
    contests = [recall_vote(row, returned) for row in june["contests"]]
    if (len({row["name"] for row in contests}) != 4
            or sorted(row["office"] for row in contests) != ["city_councilor"] * 3 + ["mayor"]):
        raise ValueError("unexpected city recall offices")
    if not all(row["strict_yes_majority"] for row in contests):
        raise ValueError("expected four strict Yes majorities in this retained case")

    vacancy = facts["city_vacancy_notice"]
    if (vacancy["record_type"] != "vacancy_process_notice"
            or vacancy["describes_majority_appointment_by_remaining_council_members"] is not True
            or vacancy["ties_application_opening_to_certification"] is not True
            or vacancy["names_a_selected_appointee"] is not False):
        raise ValueError("appointment procedure is not evidence of an appointment")

    nov = facts["city_mayor_election"]
    mayor = facts["city_mayor_minutes"]
    if not _day(june["election_date"]) < _day(nov["election_date"]) < _day(mayor["meeting_date"]):
        raise ValueError("city stage dates are out of order")
    returns, city_voters, valid_nov = (_count(nov[k]) for k in (
        "returned_ballots", "registered_voters", "cast",
    ))
    choices = {key: _count(value) for key, value in nov["choices"].items()}
    if (not 0 < returns <= city_voters or not 0 < valid_nov <= returns or sum(choices.values()) != valid_nov
            or valid_nov + _count(nov["undervotes"]) + _count(nov["overvotes"]) != returns
            or "miscellaneous_writeins" not in choices or len(choices) != 4):
        raise ValueError("successor election denominator mismatch")
    ranked = sorted(choices, key=choices.get, reverse=True)
    elected = ranked[0]
    if (elected == "miscellaneous_writeins" or choices[elected] == choices[ranked[1]]
            or elected != mayor["mayor_named"] or not mayor["documented_action"]):
        raise ValueError("elected choice and observed mayor do not match")

    return {
        "schema": "institutional-lab/oregon-recall-and-installation-stages/v1",
        "stage_status_meanings": {
            "confirmed": "affirmatively evidenced in the retained record",
            "not_approved": "explicitly lacked procedural approval",
            "not_reached": "downstream stage did not occur in this effort",
            "not_observed": "retained evidence does not establish either occurrence or absence",
            "passed": "official contest counts show the arithmetic Yes majority",
        },
        "source_locators": {
            k: {x: row[x] for x in ("url", "locator", "raw_pdf") if x in row}
            for k, row in sources.items()
        },
        "oregon_governor_2026": {
            **state,
            "signature_threshold": {
                "share": threshold_rate,
                "published_petition_minimum": state["published_min_valid_signatures"],
                "denominator_election_year": abstract["election_year"],
                "certified_abstract": {
                    **sig, "gubernatorial_votes_denominator": abstract_votes,
                    "governor_column_totals": abstract["column_totals"],
                },
                "blue_book_separate_figure": {
                    **blue, "gubernatorial_votes_denominator": blue_votes,
                    "denominator_minus_certified_abstract": blue_votes - abstract_votes,
                    "derived_minimum_minus_published": (
                        blue["minimum_valid_signatures"] - state["published_min_valid_signatures"]
                    ),
                },
            },
            "stages": {
                "prospective_filing": "confirmed", "authorized_circulation": "not_approved",
                "signature_verification": "not_reached", "verified_signature_count": "not_observed",
                "recall_vote": "not_reached", "successor_selection_in_this_effort": "not_reached",
            },
        },
        "gervais_2024": {
            "june_recall_canvass": {
                "election_date": june["election_date"], "registered_voters": registered,
                "returned_ballots": returned, "contests": contests,
                "strict_yes_majority_count": sum(row["strict_yes_majority"] for row in contests),
            },
            "separate_vacancy_process": {
                **vacancy, "intervening_filled_vacancy_evidenced": None,
            },
            "november_mayor_election": {
                **nov, "elected": elected, "elected_votes": choices[elected],
                "elected_share_of_valid_contest_votes": str(Fraction(choices[elected], valid_nov)),
                "elected_share_of_returned_ballots": str(Fraction(choices[elected], returns)),
            },
            "later_observation_of_elected_mayor": {
                **mayor, "exact_installation_date": None,
            },
            "stages": {
                "prospective_filing_record": "not_observed", "circulation_approval_record": "not_observed",
                "verified_signature_count": "not_observed", "june_recall_vote": "confirmed",
                "strict_yes_majority": "passed", "vacancy_process_notice": "confirmed",
                "interim_appointment": "not_observed", "later_mayor_selection_by_election": "confirmed",
                "elected_mayor_exercising_office_by_observation_date": "confirmed",
                "exact_installation_date": "not_observed",
            },
        },
        "scope": [
            "Finite historically sourced stage observation, not legal advice or a claim about current law.",
            "The 2022 certified gubernatorial abstract reconciles the published petition minimum. The "
            "separately printed Blue Book denominator and its contradictory arithmetic are retained rather "
            "than silently corrected. No cause of the discrepancy is inferred.",
            "A prospective filing is not approved circulation; missing verified signatures are not zero. "
            "No statewide removal vote occurred under this closed petition.",
            "The four June contests had different counts of valid Yes/No votes on the same reported "
            "number of returned ballots. The hypothetical check counts only other returned ballots as "
            "No; excludes nonvoters and unreturned ballots and is not an alternative legal result.",
            "A vacancy-process notice is not an appointment. The later mayoral election and city minutes "
            "are separate evidence of selection and documented performance of the role, respectively. "
            "The meeting is evidence that the elected mayor was exercising office by then, not when "
            "he was first sworn in or proof concerning any intervening appointment or councillor.",
            "No pooling across contests/jurisdictions/stages, no signature-to-ballot matching, no "
            "removal-to-replacement rate, regime inference, or behavioral counterfactual.",
        ],
    }


def parse_abstract_total(layout):
    if "General Election Abstract of Votes" not in layout or not re.search(r"(?m)^\s*Governor\s*$", layout):
        raise ValueError("expected certified governor abstract page")
    row_pattern = r"(?m)^\s*TOTAL[ \t]+" + r"[ \t]+".join([r"([0-9][0-9,]*)"] * 6) + r"[ \t]*$"
    totals = re.findall(row_pattern, layout)
    if len(totals) != 1:
        raise ValueError("expected exactly one six-column TOTAL row")
    return tuple(int(value.replace(",", "")) for value in totals[0])


def _pdf_layout(folder, entry, start, end):
    pin = entry["raw_pdf"]
    raw = (Path(folder) / pin["filename"]).read_bytes()
    if len(raw) != pin["bytes"] or sha256(raw).hexdigest() != pin["sha256"]:
        raise ValueError(f"{pin['filename']} SHA256 mismatch")
    return subprocess.run(
        ["pdftotext", "-f", str(start), "-l", str(end), "-layout", "-", "-"],
        input=raw, capture_output=True, check=True,
    ).stdout.decode("utf-8")


def _int(text):
    return int(text.replace(",", ""))


def _contest_headers_and_totals(block, facts):
    numeric = r"([0-9][0-9,]*)"
    voter_line = re.findall(
        r"(?m)^[ \t]*[0-9]+[ \t]+[0-9]+[ \t]+[0-9.]+%[ \t]+"
        + numeric + r"[ \t]+" + numeric + r"[ \t]+[0-9.]+%[ \t]*$", block
    )
    expected = (facts["returned_ballots"], facts["registered_voters"])
    if len(voter_line) != 1 or tuple(map(_int, voter_line[0])) != expected:
        raise ValueError("raw contest returned/registered totals disagree")


def _contest_count(block, row_name, with_percent):
    numeric = r"([0-9][0-9,]*)"
    pct = r"[ \t]+[0-9.]+%" if with_percent else ""
    rows = re.findall(r"(?m)^[ \t]*" + re.escape(row_name) + r"[ \t]+" + numeric + pct
                      + r"[ \t]+" + numeric + pct + r"[ \t]*$", block)
    if len(rows) != 1 or _int(rows[0][0]) != _int(rows[0][1]):
        raise ValueError(f"expected matching Vote by Mail and Total values: {row_name}")
    return _int(rows[0][1])


def verify_raw(folder, sources):
    abstract = sources["state_vote_basis_certified_abstract"]
    if parse_abstract_total(_pdf_layout(folder, abstract, 4, 4)) != tuple(
            abstract["facts"]["column_totals"].values()):
        raise ValueError("raw certified governor abstract differs from transcription")

    june = sources["city_recall_canvass"]
    layout = _pdf_layout(folder, june, 1, 2)
    headings = list(re.finditer(r"(?m)^Recall of (.+?), City of Gervais, (Mayor|City Councilor) - Vote For 1$",
                                layout))
    facts = june["facts"]
    if ("6/18/2024" not in layout or "Official Results" not in layout
            or len(headings) != len(facts["contests"])):
        raise ValueError("unexpected June recall layout or coverage")
    names = {"yes": "YES", "no": "NO", "cast": "Cast Votes:", "undervotes": "Undervotes:",
             "overvotes": "Overvotes:", "unresolved_writeins": "Unresolved Write-in:"}
    for i, h in enumerate(headings):
        row = facts["contests"][i]
        if h[1] != row["name"] or h[2].lower().replace(" ", "_") != row["office"]:
            raise ValueError("unexpected June recall contest")
        block = layout[h.end():headings[i + 1].start() if i + 1 < len(headings) else len(layout)]
        _contest_headers_and_totals(block, facts)
        if any(_contest_count(block, label, key in ("yes", "no", "cast")) != row[key]
               for key, label in names.items()):
            raise ValueError("raw June recall votes differ from transcription")

    nov = sources["city_mayor_election"]
    layout = _pdf_layout(folder, nov, 17, 17)
    blocks = re.split(r"(?m)^City of ", layout)
    races = [b for b in blocks[1:] if b.splitlines()[0] == "Gervais, Mayor, 2-Year Term"]
    if "11/5/2024" not in layout or "Official Results" not in layout or len(races) != 1:
        raise ValueError("unexpected November Gervais contest layout")
    block = races[0]
    facts = nov["facts"]
    _contest_headers_and_totals(block, facts)
    for key, expected in facts["choices"].items():
        label = "Misc Write-in (W)" if key == "miscellaneous_writeins" else key
        if _contest_count(block, label, True) != expected:
            raise ValueError("raw November choice votes differ from transcription")
    for key, label in (("cast", "Cast Votes:"), ("undervotes", "Undervotes:"), ("overvotes", "Overvotes:")):
        if _contest_count(block, label, key == "cast") != facts[key]:
            raise ValueError("raw November contest totals differ from transcription")


def replay(path=SOURCES, *, source_dir=None):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("normalized official-source transcription SHA256 mismatch")
    facts = json.loads(raw)
    if source_dir is not None:
        verify_raw(source_dir, facts["sources"])
    result = summarize(facts)
    result["normalized_source_receipt"] = {
        "sha256": SOURCE_SHA256, "bytes": len(raw),
        "scope": "Hash pins the checked-in fact transcription. The certified abstract and two official "
        "county results have separate raw PDF pins and optional replay; the other records were manually transcribed.",
    }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-source-dir", type=Path,
                        help="verify optional raw or-2022-abstract.pdf, gervais-june.pdf, and gervais-nov.pdf")
    parser.add_argument("--output", type=Path, help="new path (never overwritten)")
    args = parser.parse_args()
    rendered = json.dumps(replay(source_dir=args.verify_source_dir), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        with args.output.open("x", encoding="utf-8") as out:
            out.write(rendered)


if __name__ == "__main__":
    main()
