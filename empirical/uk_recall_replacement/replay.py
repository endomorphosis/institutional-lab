"""Replay observed UK petition routes and immediate by-election selections."""
from collections import Counter
from datetime import date
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = HERE / "cases.json"
ROUTES = ("threshold_failed", "threshold_passed", "early_resignation")


def classify(row):
    end = date.fromisoformat(row["petition_end"])
    route = row["route"]
    if route not in ROUTES:
        raise ValueError("unrecognized petition route")
    selection = row["by_election"]
    out = dict(seat=row["seat"],route=route,person_changed=None,
               previous_party_changed=None,final_affiliation_changed=None,
               incumbent_ran=None,days_from_petition_end=None,
               days_from_recorded_career_end=None)
    if route == "threshold_failed":
        if selection is not None or row["career_end"] is not None:
            raise ValueError("do not attribute an immediate vacancy to a failed petition")
        return out
    if not selection or not row["career_end"] or not row["previous_winning_party"] or not row["final_recorded_affiliation"]:
        raise ValueError("missing matched vacancy or selection observations")
    poll = date.fromisoformat(selection["poll"])
    career_end = date.fromisoformat(row["career_end"])
    ran = selection["incumbent_ran"]
    changed = selection["winner"] != row["incumbent"]
    if not end <= career_end <= poll or type(ran) is not bool or not (ran or changed):
        raise ValueError("inconsistent time order or winner/candidate record")
    return dict(out,person_changed=changed,
                previous_party_changed=selection["party"] != row["previous_winning_party"],
                final_affiliation_changed=selection["party"] != row["final_recorded_affiliation"],
                incumbent_ran=ran,days_from_petition_end=(poll-end).days,
                days_from_recorded_career_end=(poll-career_end).days)


def counts(rows):
    return dict(episodes=len(rows),
                person_changed=sum(r["person_changed"] for r in rows),
                previous_party_changed=sum(r["previous_party_changed"] for r in rows),
                final_affiliation_changed=sum(r["final_affiliation_changed"] for r in rows),
                recontested=sum(r["incumbent_ran"] for r in rows),
                incumbent_returned=sum(not r["person_changed"] for r in rows))


def build(data):
    cases = data["cases"]
    if len({c["seat"] for c in cases})!=len(cases):
        raise ValueError("duplicate matched constituency")
    rows = list(map(classify,cases))
    by = Counter(r["route"] for r in rows)
    voted = [r for r in rows if r["route"] == "threshold_passed"]
    conflated = [r for r in rows if r["route"] != "threshold_failed"]
    return dict(case_count=len(rows),route_counts={k:by[k] for k in ROUTES},rows=rows,
                threshold_only=counts(voted),naive_resignation_as_success=counts(conflated))


if __name__ == "__main__":
    print(json.dumps(build(json.loads(CASES.read_text())),indent=2))
