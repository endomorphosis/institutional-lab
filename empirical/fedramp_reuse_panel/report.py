"""Reconcile public FedRAMP export snapshots without interpreting legal status."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from empirical.fedramp_reuse.report import instant, unique

HERE = Path(__file__).parent
DESIGN = "499e8b7b04222ebce46d8b936310b52c6dc3e9281a617f10f12fbc00e0f5a4a3"
FIELDS = ("product_id", "agency_id", "is_active", "is_reuse", "exp_date")


def keyed(doc):
    records = doc["data"]["atos"]
    if doc["metadata"]["total_entries"] != len(records):
        raise ValueError("metadata count mismatch")
    unique(records, "uuid")
    stamp = doc["metadata"]["export_timestamp"]
    now = instant(stamp)
    rows = {}
    for row in records:
        p, a, active, reuse, expiry = (row[k] for k in FIELDS)
        if not isinstance(p, str) or not p or not isinstance(a, str):
            raise ValueError("invalid scope key")
        if type(active) is not bool or type(reuse) is not bool:
            raise ValueError("invalid flags")
        rows[row["uuid"]] = (p, a, active, reuse, expiry, instant(expiry) if expiry != "" else None)
    return stamp, now, rows


def state(row, clock):
    if row is None:
        return "absent"
    if not (row[2] and row[3]):
        return "out_of_scope"
    return "blank" if row[5] is None else "earlier" if row[5] < clock else "at_or_after"


def sets(rows, clock):
    eligible, observed = set(), set()
    for r in rows.values():
        if r[2] and r[3]:
            eligible.add(r[:2])
            if r[5] is not None and r[5] >= clock:
                observed.add(r[:2])
    return eligible, observed


def bridge(old, new):
    return dict(old=len(old), new=len(new), added=len(new-old),
                removed=len(old-new), shared=len(old & new))


def compare(old, new):
    old_stamp, old_clock, old_rows = old
    new_stamp, new_clock, new_rows = new
    if old_clock >= new_clock:
        raise ValueError("snapshot clocks must strictly increase")
    transitions = Counter()
    changes = Counter(dict.fromkeys(FIELDS, 0))
    clock_crossings = 0
    for uid in old_rows.keys() | new_rows.keys():
        l, r = old_rows.get(uid), new_rows.get(uid)
        left, right = state(l, old_clock), state(r, new_clock)
        transitions[f"{left}->{right}"] += 1
        if l is not None and r is not None:
            for i, field in enumerate(FIELDS):
                changes[field] += l[i] != r[i]
            clock_crossings += left == "at_or_after" and right == "earlier" and l[4] == r[4]
    prior_pair, prior_witness = sets(old_rows, old_clock)
    _, rolled_witness = sets(old_rows, new_clock)
    next_pair, next_witness = sets(new_rows, new_clock)
    if not rolled_witness <= prior_witness:
        raise ValueError("fixed-record clock created a witness")
    return dict(old_export=old_stamp, new_export=new_stamp,
                uuid=bridge(old_rows.keys(), new_rows.keys()), states=dict(transitions),
                changed_fields=dict(changes), unchanged_expiry_clock_crossings=clock_crossings,
                qualifying_pair=bridge(prior_pair, next_pair),
                blank_agency_pair=[sum(not a for _,a in s) for s in (prior_pair,next_pair)],
                timestamp_witness=bridge(prior_witness, next_witness),
                rolled_old=dict(witnesses=len(rolled_witness),
                                clock_delta=len(rolled_witness)-len(prior_witness),
                                registry_delta=len(next_witness)-len(rolled_witness),
                                rolled_to_new=bridge(rolled_witness,next_witness)))


def pinned(source, pin):
    raw = (source / pin["local_name"]).read_bytes()
    if (len(raw), sha256(raw).hexdigest()) != (pin["bytes"], pin["sha256"]):
        raise ValueError("source pin mismatch")
    out = keyed(json.loads(raw))
    if out[1].date().isoformat() != pin["day"]:
        raise ValueError("unexpected UTC export day")
    return out


def render(source):
    if sha256((HERE/"DESIGN.md").read_bytes()).hexdigest() != DESIGN:
        raise ValueError("design pin mismatch")
    pins = json.loads((HERE/"sources.json").read_bytes())
    views = [pinned(source, pin) for pin in pins]
    return json.dumps(dict(schema="fedramp-reuse-panel-v1", design_sha256=DESIGN,
                           adjacent=[compare(a,b) for a,b in zip(views,views[1:])],
                           endpoints=compare(views[0],views[-1])),indent=2,sort_keys=True)+"\n"


if __name__ == "__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source",type=Path,required=True)
    cli.add_argument("--output",type=Path,required=True)
    args=cli.parse_args()
    args.output.write_text(render(args.source),encoding="utf-8")
