"""Bounded dated-source and previous forecast case-deletion audit."""
import argparse
import csv
from datetime import date
import hashlib
import json
from pathlib import Path

from .. import label_transport as prior
from .. import ruler_records as reigns

EVIDENCE = Path(__file__).with_name("evidence.json")
EVIDENCE_SHA = "9199fdd6c0c5b4f62c3b9b6b5c6bf0381e37504683b3b943098be9c4d62345ee"
COUNTRIES = ("England","Scotland")
MILESTONES = ("vacancy","offer","acceptance","assent")
CASE_KEYS = ((8,281),(25,813))


def load_evidence(path=EVIDENCE):
    body = path.read_bytes()
    if hashlib.sha256(body).hexdigest() != EVIDENCE_SHA:
        raise ValueError("evidence crosswalk pin mismatch")
    return json.loads(body)


def raw_crosswalk(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != reigns.TAB_SHA256:
        raise ValueError("archival TSV SHA-256 mismatch")
    raw = {k: {} for k in CASE_KEYS}
    with path.open(encoding="utf-8",newline="") as f:
        for x in csv.DictReader(f, delimiter="\t"):
            key = tuple(reigns._int(x[k]) for k in ("id_country","id_reign"))
            if key not in raw:
                continue
            year = reigns._int(x["year"])
            if year in raw[key]:
                raise ValueError("duplicate reign-year")
            raw[key][year] = x
    result = []
    for p,r in CASE_KEYS:
        rows = raw[p,r]
        if not rows:
            raise ValueError("missing named reign")
        a,z = min(rows),max(rows)
        beg,end = rows[a],rows[z]
        numeric = ("id_monarch","birth","death","ascension","descension")
        if any(len({reigns._int(x[k]) for x in rows.values()})!=1 for k in numeric):
            raise ValueError("ambiguous longer history in crosswalk")
        if (reigns._int(beg["ascension"])!=a or reigns._int(end["descension"])!=z
                or reigns._int(end["reign_end"])!=1):
            raise ValueError("incomplete named reign")
        result.append({
            "country":end["country"],"archive_name":end["name"],"polity":p,"reign":r,
            "ruler":reigns._int(end["id_monarch"]),"birth":reigns._int(end["birth"]),
            "death":reigns._int(end["death"]),"accession":a,"terminal_year":z,
            "source_label":reigns._int(beg["primogeniture"]),
            "authors_deposition":reigns._int(end["deposed_our"]),
            "dow_deposition":reigns._int(end["deposed_dow"]),
        })
    return result


def chronology(evidence):
    dates = {}
    events = evidence["events"]
    for raw in events:
        k,d = (raw["country"],raw["kind"]), date.fromisoformat(raw["date"])
        if (k in dates or k[0] not in COUNTRIES or k[1] not in MILESTONES
                or not raw["sources"] or any(s not in evidence["sources"] for s in raw["sources"])):
            raise ValueError("unscoped or duplicate milestone")
        dates[k] = d
    for country in COUNTRIES:
        ordered = [dates[country,k] for k in MILESTONES if (country,k) in dates]
        if len(ordered)<3 or ordered!=sorted(ordered):
            raise ValueError("incomplete or inconsistent milestone order")
    def days(a,b):
        return (dates[b]-dates[a]).days
    return {
        "events":events,
        "as_of":{
            raw:{c:{m:((c,m) in dates and dates[c,m]<=date.fromisoformat(raw))
                    for m in MILESTONES} for c in COUNTRIES}
            for raw in evidence["cutoffs"]
        },
        "distance_days":{
            "english_decision_to_scottish_decision":days(("England","vacancy"),("Scotland","vacancy")),
            "scottish_decision_to_scottish_acceptance":days(("Scotland","vacancy"),("Scotland","acceptance")),
            "english_acceptance_to_scottish_acceptance":days(("England","acceptance"),("Scotland","acceptance")),
        },
    }


def stress(records, crosswalk, previous):
    cohort = [r for r in records if r.first==r.accession]
    training = [r for r in cohort if r.accession+prior.HORIZON-1 < 1600]
    tested = [r for r in cohort if 1600 <= r.accession < 1700]
    by_key = {(r.polity,r.reign):r for r in tested}
    if set(CASE_KEYS) != {(x["polity"],x["reign"]) for x in crosswalk}:
        raise ValueError("unexpected case keys")
    for x in crosswalk:
        row = by_key.get((x["polity"],x["reign"]))
        if (row is None or not row.terminal_observed or
            (row.ruler,row.accession,row.last,row.initial_primogeniture,
             row.authors_deposition,row.dow_deposition)!=
            (x["ruler"],x["accession"],x["terminal_year"],x["source_label"],
             x["authors_deposition"],x["dow_deposition"])):
            raise ValueError("crosswalk does not match frozen held-out rows")
    retained = [r for r in tested if (r.polity,r.reign) not in CASE_KEYS]
    out={}
    for coding in prior.CODINGS:
        n, probs = prior.probabilities(training,coding)
        full = prior.summarize(prior.scored(tested,probs,coding,False))
        sliced = prior.summarize(prior.scored(retained,probs,coding,False))
        def equal(rows):
            return prior.polity_equal([
                prior.summarize(prior.scored(part,probs,coding,False))
                for part in prior.by_polity(rows).values()
            ])["resolved_mean_gain"]
        frozen = previous["codings"][coding]["forward"]["1600"]
        if (n!=frozen["train_resolved"] or full["n"]!=frozen["n"] or full["unresolved"]
            or sliced["unresolved"] or str(full["resolved_mean_gain"])!=frozen["resolved_mean_gain"]
            or str(equal(tested))!=frozen["polity_equal"]["resolved_mean_gain"]):
            raise ValueError("original frozen fold does not reproduce")
        out[coding]={
            "train_resolved":n,"full_n":full["n"],"omit_n":sliced["n"],
            "full_reign_gain":str(full["resolved_mean_gain"]),
            "omit_reign_gain":str(sliced["resolved_mean_gain"]),
            "full_equal_polity_gain":str(equal(tested)),
            "omit_equal_polity_gain":str(equal(retained)),
            "omitted_pair_scores":[str(x[3]) for x in
                prior.scored([by_key[k] for k in CASE_KEYS],probs,coding,False)],
        }
    return out


def evaluate(raw=None):
    e=load_evidence()
    previous_path=prior.DESIGN.with_name("report.json")
    for p,h in ((prior.EXTRACT,prior.SOURCE_SHA),
            (previous_path,"4eed74d7535b025725923315777e2b62195ffeb645f8342c4247d5f3f1ff97e9")):
        if hashlib.sha256(p.read_bytes()).hexdigest()!=h:
            raise ValueError(f"prior report/source pin mismatch: {p.name}")
    if raw is not None and raw_crosswalk(raw)!=e["crosswalk"]:
        raise ValueError("named raw crosswalk mismatches fixture")
    return {"archive":e["crosswalk"],"timeline":chronology(e),
            "forward":stress(reigns.load_extract(),e["crosswalk"],json.loads(previous_path.read_bytes()))}


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--raw-tsv",type=Path)
    args=cli.parse_args()
    print(json.dumps(evaluate(args.raw_tsv),indent=2,sort_keys=True))
