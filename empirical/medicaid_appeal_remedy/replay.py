"""Reproduce the MCPAR plan-scope appeal margin audit (stdlib only)."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
KEY = ("State", "Program", "Reporting_Period_Start_Date",
       "Reporting_Period_End_Date", "Plan_or_BSS")
MEASURES = {
    "total": "plan_resolvedAppeals",
    "topic": "plan_resolvedReductionSuspensionTerminationOfPreviouslyAuthorizedServiceAppeals",
    "denied": "plan_appealsDenied",
    "partial": "plan_appealsResolvedInPartialFavorOfEnrollee",
    "full": "plan_appealsResolvedInFavorOfEnrollee",
}
FIELDS = KEY + tuple(MEASURES)
MISSING = "<absent>"
COUNT = re.compile(r"(?:[0-9]+|[1-9][0-9]{0,2}(?:,[0-9]{3})+)", re.ASCII)


def checked(path, pin):
    raw = Path(path).read_bytes()
    if len(raw) != pin["bytes"] or hashlib.sha256(raw).hexdigest() != pin["sha256"]:
        raise ValueError(f"{path}: source differs from pin")
    return raw


def status(value):
    if COUNT.fullmatch(value):
        return "numeric"
    if value in ("N/A", "NR"):
        return value
    if value in (MISSING, ""):
        return "missing"
    raise ValueError(f"unrecognized response {value!r}")


def project(raw):
    """Project exact keys and raw responses; do not reconcile across periods."""
    key_rows = {}
    ids = {qid: name for name, qid in MEASURES.items()}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline="")):
        name = ids.get(row["Question_ID"])
        if name is None:
            continue
        key = tuple(row[k] for k in KEY)
        if not all(key) or row["Measure_Number"]:
            raise ValueError("unscoped or repeated-measure source row")
        slot = key_rows.setdefault(key, {})
        if name in slot:
            raise ValueError(f"duplicate scope and measure: {key!r} {name}")
        value = row["Response"]
        if value == MISSING:
            raise ValueError("reserved missing marker in source")
        status(value)
        slot[name] = value
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n", quoting=csv.QUOTE_ALL)
    writer.writerow(FIELDS)
    for key, slot in sorted(key_rows.items()):
        writer.writerow((*key, *(slot.get(k, MISSING) for k in MEASURES)))
    return buf.getvalue().encode()


def bounds(total, topic, outcome):
    if not (0 <= topic <= total and 0 <= outcome <= total):
        raise ValueError("infeasible common-universe margins")
    return [max(0, topic+outcome-total), min(topic, outcome)]


def replay(projection):
    reader = csv.DictReader(io.StringIO(projection.decode(), newline=""))
    if tuple(reader.fieldnames or ()) != FIELDS:
        raise ValueError("unexpected projection schema")
    previous = None
    all_states, eligible_states = set(), set()
    outcomes = ("full", "any_favorable", "denied")
    sums = dict.fromkeys(("total","topic","partial",*outcomes), 0)
    localized = {k: [0,0] for k in outcomes}
    classifications = Counter(dict.fromkeys((
        "missing_or_nonnumeric_total", "missing_or_nonnumeric_topic",
        "missing_or_nonnumeric_disposition", "topic_exceeds_total",
        "outcomes_do_not_partition", "included"), 0))
    coverage = {k: Counter(dict.fromkeys(("numeric","N/A","NR","missing"),0))
                for k in MEASURES}
    discrepancies = dict(positive_rows=0, negative_rows=0, exact_rows=0,
                         signed_difference=0, absolute_difference=0)
    support = dict(positive_total_rows=0, positive_topic_rows=0, zero_total_rows=0)
    numeric_total_sum = 0
    for row in reader:
        key = tuple(row[k] for k in KEY)
        if not all(key) or (previous is not None and key <= previous):
            raise ValueError("projection keys must be complete, unique and sorted")
        previous = key
        all_states.add(key[0])
        vals = {}
        for m in MEASURES:
            st = status(row[m])
            coverage[m][st] += 1
            if st == "numeric":
                vals[m] = int(row[m].replace(",", ""))
        if "total" in vals:
            numeric_total_sum += vals["total"]
        if "total" not in vals:
            reason = "missing_or_nonnumeric_total"
        elif "topic" not in vals:
            reason = "missing_or_nonnumeric_topic"
        elif len(vals) < 5:
            reason = "missing_or_nonnumeric_disposition"
        elif vals["topic"] > vals["total"]:
            reason = "topic_exceeds_total"
        else:
            d = vals["denied"] + vals["partial"] + vals["full"] - vals["total"]
            discrepancies["signed_difference"] += d
            discrepancies["absolute_difference"] += abs(d)
            discrepancies["positive_rows" if d > 0 else
                          "negative_rows" if d < 0 else "exact_rows"] += 1
            reason = "outcomes_do_not_partition" if d else "included"
        classifications[reason] += 1
        if reason != "included":
            continue
        n,t = vals["total"], vals["topic"]
        eligible_states.add(key[0])
        support["positive_total_rows" if n else "zero_total_rows"] += 1
        support["positive_topic_rows"] += bool(t)
        vals["any_favorable"] = vals["full"] + vals["partial"]
        for k in sums:
            sums[k] += vals[k]
        for k in outcomes:
            lo,hi = bounds(n,t,vals[k])
            localized[k][0] += lo
            localized[k][1] += hi
    intervals = {}
    for k in outcomes:
        pooled = bounds(sums["total"],sums["topic"],sums[k])
        lo,hi = localized[k]
        intervals[k] = dict(by_plan=[lo,hi], pooled=pooled,
                            by_plan_width=hi-lo, pooled_width=pooled[1]-pooled[0])
    return dict(rows=sum(classifications.values()), state_labels=len(all_states),
                included_state_labels=len(eligible_states),
                classification=dict(classifications),
                coverage={k:dict(v) for k,v in coverage.items()},
                all_numeric_reported_total_sum=numeric_total_sum,
                disposition_discrepancies=discrepancies, classified_support=support,
                included_margins=sums, overlap_intervals=intervals,
                projection_sha256=hashlib.sha256(projection).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path)
    parser.add_argument("--dictionary", type=Path)
    parser.add_argument("--projection-output", type=Path)
    args = parser.parse_args()
    pins = json.loads((HERE / "sources.json").read_bytes())
    if args.dictionary is not None:
        checked(args.dictionary,pins["dictionary"])
    if args.raw is not None:
        projection = project(checked(args.raw,pins["csv"]))
    else:
        projection = checked(HERE / "projection.csv",pins["projection"])
    if args.projection_output is not None:
        args.projection_output.write_bytes(projection)
    print(json.dumps(replay(projection),indent=2,sort_keys=True))


if __name__ == "__main__":
    main()
