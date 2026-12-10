"""Replay a synthetic observation contrast anchored to pinned reporting guidance."""
from argparse import ArgumentParser
from dataclasses import asdict
from itertools import product
import json
from pathlib import Path

from empirical.ohie_coverage.replay import extract_pdf, verify_phrase
from institutional_lab.nhs_rtt_episode import Event, elapsed, replay, view

HERE = Path(__file__).resolve().parent
MODES = ("first_miss_demonstrated", "first_miss_not_demonstrated", "provider_cancel", "patient_cancel")
TRIGGERS = (None, "clinician_reoffer_decision", "patient_rebook_contact")
SERVICES = (None, (155, 160), (165, 180))
OBSERVE = (126, 129, 130, 132, 135, 140, 150, 165, 180)
B = (Event(80, "refer"),)


def read_source(folder):
    pins = json.loads((HERE / "sources.json").read_bytes())
    p = extract_pdf(folder, "rtt-v50.pdf", pins["rtt-v50.pdf"])
    cues = {
        9: ("First definitive treatment starts", "removed from the numerator and denominator"),
        15: ("3.4.5 Clock start following DNA", "the date that the patient contacts the trust to rebook"),
        16: ("the clock should still start from the decision to offer",),
        22: ("Patient DNAs at any other point on the RTT pathway will not stop the RTT clock",),
        23: ("a new clock would start (at zero) on the date that the provider",),
        26: ("A cancelled or rearranged appointment, either patient-initiated or provider-initiated, will not in",),
        41: ("a ‘snapshot’ on the last day of the reporting",),
        46: ("exactly 18 weeks (126 days)",),
    }
    for i, v in cues.items():
        for phrase in v:
            verify_phrase(p[i], phrase)


def fixture(mode, trigger, service):
    es = [Event(0, "refer"), Event(5, "book", 130), Event(130, mode)]
    if trigger:
        es.append(Event(135, trigger))
    if service:
        attend, start = service
        es.extend((Event(attend - 1, "book", attend), Event(attend, "attend"), Event(start, "definitive_treatment")))
    return tuple(es)


def build():
    result = []
    for mode, trigger, service in product(MODES, TRIGGERS, SERVICES):
        # A nullified original episode has no later treatment in this narrow model
        # unless a restart event explicitly occurs.
        if mode == MODES[0] and trigger is None and service is not None:
            continue
        ev = fixture(mode, trigger, service)
        obs = {}
        for day in OBSERVE:
            a = replay(ev, day)
            obs[str(day)] = {"a_clock_start": a.clock_start, "a_slot": a.appointment,
                             **view((a, replay(B, day)), day)}
        final = replay(ev, OBSERVE[-1])
        result.append(dict(mode=mode, trigger=trigger, service=service, events=[asdict(x) for x in ev],
                           snapshots=obs, endpoint=elapsed(final), nullified_periods=final.nullified_periods))
    return {"case_count": len(result), "cases": result,
            "scope": "synthetic held schedules, historical NHS guidance, no estimate of real patient outcomes"}


def canonical(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--source-dir", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    if args.source_dir:
        read_source(args.source_dir)
    body = canonical(build())
    path = HERE / "report.json"
    if args.write:
        if not args.source_dir:
            p.error("--write requires --source-dir")
        path.write_bytes(body)
    elif body != path.read_bytes():
        raise SystemExit("fixture replay differs")
    print(body.decode(), end="")


if __name__ == "__main__":
    main()
