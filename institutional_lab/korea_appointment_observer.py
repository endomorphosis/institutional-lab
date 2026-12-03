"""Date-only primary-source observer for one South Korean court appointment."""

import argparse
from datetime import date
from enum import Enum
from hashlib import sha256
import json
from pathlib import Path


INPUT = Path(__file__).resolve().parents[1] / "validation/korea_appointment_observer/events.json"
INPUT_SHA256 = "1ac62f1127e0b8ed5abdff733af57d9fc5e5bb59fd2b1fe252953e97f7ac603d"
SUBJECT = "Ma Eun-hyuk"
HAN = "Han Duck-soo"
CHOI = "Choi Sang-mok"
OTHERS = ["Jeong Gye-seon", "Cho Han-chang"]
SOURCES = {
    "omission.pdf": {
        "url": ("https://www.ccourt.go.kr/common/board/Download.do?bcIdx=2996062&cbIdx=1128"
                "&streFileNm=4654af81-533f-4a29-8039-c200472e959d.pdf"),
        "sha256": "a85ec962998d2d48186e2e5c6f51b90eb3b97259ebd2e733958ba72b6dc22681",
        "bytes": 223970, "owner": "Constitutional Court of Korea",
        "locator": "2025Hun-Ra1, press release disposition, background, and article 66(2)",
    },
    "appointment.pdf": {
        "url": "https://www.opm.go.kr/opm/news/press-release.do?articleNo=158794&attachNo=147210&mode=download",
        "sha256": "d2fab6f925e4a67a421140b8ce9e86cc5ba0d0a769a7bccbc1567ef48a4c999c",
        "bytes": 72079, "owner": "Office for Government Policy Coordination / Prime Minister's Secretariat",
        "locator": "Statement reports the completed act on page 2; its official listing supplies the date",
        "official_listing_not_pinned": ("https://www.opm.go.kr/opm/news/press-release.do?"
                                        "article.offset=1110&articleLimit=10&articleNo=158794&mode=view"),
    },
    "han.html": {
        "url": "https://www.ccourt.go.kr/site/kor/ex/bbs/View.do?bcIdx=4253139&cbIdx=1106",
        "sha256": "38d31426fa1be7014613ff466e9597595ebb86e1d6b35d054671b62bffba0e33",
        "bytes": 139684, "owner": "Constitutional Court of Korea",
        "locator": "2024Hun-Na9 case summary, background and procedural threshold / separate opinions",
    },
    "court-history.html": {
        "url": "https://ccourt.go.kr/site/history/02/10201000000002020101203.jsp",
        "sha256": "75d2cdde7824b4d9e282f65c62fe8d46a65cd64c55dc621ca9897e4b99676d36",
        "bytes": 159773, "owner": "Constitutional Court of Korea",
        "locator": "Official chronology, 2025 April 9 entry for Ma Eun-hyuk",
    },
}


class Kind(str, Enum):
    ELECTION = "assembly_election"
    SUSPENSION = "acting_office_suspension_and_transition"
    OTHERS = "appointments_of_other_elected_candidates"
    RULING = "omission_competence_ruling"
    RESTORATION = "acting_office_restoration"
    ACT = "executive_report_of_appointment_act"
    ENTRY = "court_history_entry"


_KIND_SOURCE = dict(zip(Kind, ("omission.pdf",)*4 + ("han.html", "appointment.pdf", "court-history.html")))


def _check(condition, error):
    if not condition:
        raise ValueError(error)


def _date(value):
    _check(type(value) is str, "local calendar date string required")
    day = date.fromisoformat(value)
    _check(day.isoformat() == value, "canonical local calendar date required")
    return day


def initiation_thresholds(affirmative, cast, seats):
    """Compare initiation thresholds only; neither formula decides removal."""
    _check(all(type(value) is int for value in (affirmative, cast, seats)) and 0 <= affirmative <= cast <= seats
           and seats > 0, "inconsistent legislative vote counts")
    ordinary = seats//2 + 1
    presidential = (2*seats + 2)//3
    return {
        "recorded_affirmative_votes": affirmative, "recorded_votes_cast": cast,
        "reference_seat_denominator": seats,
        "reference_denominator_scope": "Supplied Assembly seat-count comparator, distinct from the recorded votes cast.",
        "applied_ordinary_majority": {"threshold": ordinary, "met": affirmative >= ordinary},
        "presidential_two_thirds_not_applied": {"threshold": presidential, "met": affirmative >= presidential},
        "scope": "Arithmetic sensitivity for initiation only. Court applied the ordinary-majority rule "
                 "for prime minister; two-thirds is the comparison urged in separate inadmissibility opinions.",
    }


def _validate(events):
    _check(type(events) is list and len(events) == len(Kind), "expected seven typed events")
    by_kind = {}
    prev = None
    for event, expected in zip(events, Kind):
        _check(type(event) is dict and set(event) == {"kind", "date", "source", "detail"},
               "invalid date-only event record")
        _check(event["kind"] == expected.value and event["source"] == _KIND_SOURCE[expected],
               "unexpected event kind, source, or order")
        day = _date(event["date"])
        _check(prev is None or prev < day, "event dates must be strictly increasing")
        prev = day
        _check(type(event["detail"]) is dict, "event detail must be an object")
        by_kind[expected] = event
    details = {kind: event["detail"] for kind, event in by_kind.items()}
    _check(details[Kind.ELECTION] == {"elected": [SUBJECT, *OTHERS]}, "incorrect Assembly-election scope")
    _check(details[Kind.SUSPENSION] == {"suspended": HAN, "acting_successor": CHOI},
           "incorrect acting-office suspension or transition")
    _check(details[Kind.OTHERS] == {"appointing_actor": CHOI, "other_appointees": OTHERS},
           "other appointments cannot stand in for subject appointment")
    ruling = details[Kind.RULING]
    _check(set(ruling) == {"case", "operative_infringement_finding_unanimous",
                           "separate_admissibility_reasoning_judges", "status_declaration_or_immediate_appointment_request",
                           "duty_to_act_in_line_with_ruling_under_article_66_2"}
           and ruling["case"] == "2025Hun-Ra1" and ruling["operative_infringement_finding_unanimous"] is True
           and type(ruling["separate_admissibility_reasoning_judges"]) is int
           and ruling["separate_admissibility_reasoning_judges"] == 3
           and ruling["status_declaration_or_immediate_appointment_request"] == "inadmissible"
           and ruling["duty_to_act_in_line_with_ruling_under_article_66_2"] is True,
           "omission ruling must retain operative finding, inadmissible relief and separate duty")
    restoration = details[Kind.RESTORATION]
    _check(set(restoration) == {"case", "acting_officer_restored", "final_court_disposition", "court_positions",
                                "assembly_affirmative_votes_reported", "assembly_votes_cast_reported",
                                "assembly_reference_seats_for_arithmetic"}
           and restoration["case"] == "2024Hun-Na9" and restoration["acting_officer_restored"] == HAN
           and restoration["final_court_disposition"] == "impeachment_petition_rejected",
           "incorrect impeachment disposition")
    votes = restoration["court_positions"]
    _check(type(votes) is dict and votes == {"reject_on_merits": 5, "uphold_removal": 1, "inadmissible": 2}
           and all(type(value) is int for value in votes.values()), "incorrect court positions")
    threshold_inputs = tuple(restoration[k] for k in (
        "assembly_affirmative_votes_reported", "assembly_votes_cast_reported", "assembly_reference_seats_for_arithmetic",
    ))
    _check(all(type(value) is int for value in threshold_inputs) and threshold_inputs == (192, 192, 300),
           "incorrect pinned vote counts or reference denominator")
    _check(details[Kind.ACT] == {"appointing_actor": HAN, "appointee": SUBJECT,
                                 "evidence_type": "acting_president_public_statement_reporting_completed_act"},
           "incorrect report of appointment act")
    _check(details[Kind.ENTRY] == {"entered": SUBJECT, "record_label": "court_history_records_taking_office"},
           "incorrect court-history entry")
    return by_kind


def _project(events, cut):
    observed = {kind: event for kind, event in events.items() if _date(event["date"]) <= cut}
    last_recorded_acting_officer = (
        HAN if Kind.RESTORATION in observed else CHOI if Kind.SUSPENSION in observed else None
    )
    return {
        "as_of_local_date_inclusive": cut.isoformat(),
        "assembly_election_observed": Kind.ELECTION in observed,
        "other_elected_candidate_appointments_observed": Kind.OTHERS in observed,
        "omission_competence_ruling_observed": Kind.RULING in observed,
        "han_restoration_observed": Kind.RESTORATION in observed,
        "ma_appointment_act_report_observed": Kind.ACT in observed,
        "ma_taking_office_in_court_history_observed": Kind.ENTRY in observed,
        "last_acting_officer_named_by_observed_transition": last_recorded_acting_officer,
        "direct_seating_or_immediate_appointment_awarded_in_omission_case": (
            False if Kind.RULING in observed else None
        ),
    }


def as_of(events, local_date):
    """Evidence projection, not an inferred office or authority status at an instant."""
    return _project(_validate(events), _date(local_date))


def _days(events, start, stop):
    return (_date(events[stop]["date"]) - _date(events[start]["date"])).days


def observe(payload):
    _check(type(payload) is dict and set(payload) == {"schema", "subject", "events", "checkpoint_dates"}
           and payload["schema"] == "korea-ma-appointment-event-transcription/v1"
           and payload["subject"] == SUBJECT, "unsupported event-transcription schema")
    events = _validate(payload["events"])
    cut = payload["checkpoint_dates"]
    _check(type(cut) is list and bool(cut), "invalid projection dates")
    days = [_date(value) for value in cut]
    _check(days == sorted(set(days)), "projection dates must be unique and increasing")
    restoration = events[Kind.RESTORATION]["detail"]
    clocks = {
        "ruling_to_executive_appointment_act_report": _days(events, Kind.RULING, Kind.ACT),
        "ruling_to_court_history_taking_office": _days(events, Kind.RULING, Kind.ENTRY),
        "assembly_election_to_executive_appointment_act_report": _days(events, Kind.ELECTION, Kind.ACT),
        "assembly_election_to_court_history_taking_office": _days(events, Kind.ELECTION, Kind.ENTRY),
        "ruling_to_han_restoration": _days(events, Kind.RULING, Kind.RESTORATION),
        "han_restoration_to_executive_appointment_act_report": _days(events, Kind.RESTORATION, Kind.ACT),
    }
    _check(clocks["ruling_to_han_restoration"] + clocks["han_restoration_to_executive_appointment_act_report"]
           == clocks["ruling_to_executive_appointment_act_report"], "clock segmentation mismatch")
    return {
        "schema": "korea-ma-appointment-observer/v1",
        "subject": SUBJECT,
        "pinned_sources": SOURCES,
        "assembly_reference_unpinned_context": ("https://www.loc.gov/item/global-legal-monitor/"
                                                "2025-06-03/south-korea-constitutional-court-"
                                                "dismisses-prime-ministers-impeachment/"),
        "scope": [
            "Read-only observer of one case, using a manually normalized transcription. Optional source verification "
            "checks exact source bytes, not automated translation or adjudication.",
            "The omission ruling found a competence infringement and did not directly seat Ma or grant the request "
            "for immediate appointment. Procedural inadmissibility of that requested relief is separate from "
            "the article 66(2) duty to act in line with the ruling.",
            "The court's ordinary-majority initiation rule and rejected impeachment petition are separate from Ma's "
            "appointment; the presidential threshold comparison does not supply an alternate governing rule.",
            "Dates are Korean local calendar days, not timestamps. The executive statement's report of completing the "
            "appointment and the court's later record of taking office are separate endpoints; legal effective time "
            "or duration of actor-specific authority is not inferred.",
            "Elapsed dates, including the arithmetic split at Han's restoration, do not identify compliance rates, "
            "causation, strategy, or who caused a delay.",
        ],
        "events": list(events.values()),
        "projections": [_project(events, day) for day in days],
        "elapsed_korean_calendar_days": clocks,
        "han_impeachment_initiation_threshold_comparison": initiation_thresholds(
            restoration["assembly_affirmative_votes_reported"], restoration["assembly_votes_cast_reported"],
            restoration["assembly_reference_seats_for_arithmetic"],
        ),
    }


def verify_sources(source_dir):
    for name, pin in SOURCES.items():
        raw = (Path(source_dir)/name).read_bytes()
        _check(len(raw) == pin["bytes"] and sha256(raw).hexdigest() == pin["sha256"],
               f"{name}: pinned source bytes mismatch")


def replay(path=INPUT):
    raw = Path(path).read_bytes()
    _check(sha256(raw).hexdigest() == INPUT_SHA256, "normalized event transcription SHA256 mismatch")
    return {
        **observe(json.loads(raw)),
        "normalized_transcription": {"sha256": INPUT_SHA256, "bytes": len(raw)},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=INPUT)
    parser.add_argument("--verify-source-dir", type=Path)
    parser.add_argument("--as-of")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    protected = [args.input]
    if args.verify_source_dir is not None:
        verify_sources(args.verify_source_dir)
        protected += [args.verify_source_dir/name for name in SOURCES]
    if args.output is not None:
        for source in protected:
            same = args.output.resolve() == source.resolve() or (args.output.exists() and args.output.samefile(source))
            _check(not same, "output must not overwrite input")
    result = replay(args.input)
    if args.as_of is not None:
        result = as_of(result["events"], args.as_of)
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        args.output.write_text(rendered, encoding="utf-8")


if __name__ == "__main__":
    main()
