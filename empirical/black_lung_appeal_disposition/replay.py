"""Reconcile printed disposition paths without imputing a reversal mechanism."""
import argparse
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "disposition.json"
REPORT = HERE / "report.json"
BINARY = ("approved", "denied")
STATUSES = (*BINARY, "withdrawn", "other")


def counts(data, keys):
    if set(data)!=set(keys) or any(type(v) is not int or v<0 for v in data.values()):
        raise ValueError("invalid disposition fields")
    return sum(data.values())


def compatible_round(count, total, pct):
    return (2*pct-1)*total <= 200*count < (2*pct+1)*total


def sensitivity(denied, pct, approved, printed_approved_losses):
    # This reconstructs compatible integers, not the underlying records.
    k = counts(pct, STATUSES)
    if k != 100:
        raise ValueError("unexpected reported percent margins")
    n, published = denied["appealed"], denied["final"]
    deficit = n - sum(published.values())

    def ok(row):
        return min(row.values()) >= 0 and all(compatible_round(row[s],n,pct[s]) for s in STATUSES)

    repairs = [dict(status=s,count=published[s]+deficit) for s in STATUSES
               if ok({**published,s:published[s]+deficit})]
    choices = [[v for v in range(n+1) if compatible_round(v,n,pct[s])] for s in STATUSES]
    admissible = [a for a,d,w in product(*choices[:3]) if n-a-d-w in choices[3]]
    lo,hi = min(admissible),max(admissible)
    return dict(single_cell_repairs=repairs,compatible_tables=len(admissible),
                denied_to_approved_bounds=[lo,hi],
                gross_binary_flip_bounds=[printed_approved_losses+x for x in (lo,hi)],
                signed_binary_approval_change_bounds=[x-printed_approved_losses for x in (lo,hi)],
                paired_ranking_robust=(F(printed_approved_losses,approved["appealed"]) < F(lo,n)
                    and F(hi,denied["appealed"]+denied["not_appealed"]) <
                    F(printed_approved_losses,approved["appealed"]+approved["not_appealed"])))


def analyze(fixture):
    initial, paths = fixture["initial"], fixture["paths"]
    all_rows = counts(initial, STATUSES)
    if set(paths)!=set(BINARY):
        raise ValueError("missing binary-origin path")
    rows, flips = {}, {}
    for orig, opposite in (BINARY, BINARY[::-1]):
        p = paths[orig]
        if set(p)!={"appealed","not_appealed","final"}:
            raise ValueError("bad path fields")
        n = counts({k:p[k] for k in ("appealed","not_appealed")}, ("appealed","not_appealed"))
        terminal=counts(p["final"], STATUSES)
        gap=terminal-p["appealed"]
        if n!=initial[orig] or gap!=(20 if orig=="denied" else 0) or not p["appealed"]:
            raise ValueError("unexpected nonclosing disposition path")
        flips[orig] = p["final"][opposite]
        rows[orig] = dict(appeal_rate=str(F(p["appealed"], n)),
                          opposite_given_appeal=str(F(flips[orig], p["appealed"])),
                          opposite_given_initial=str(F(flips[orig], n)))
    totals=dict(all=all_rows,
                binary_initial=sum(initial[k] for k in BINARY),
                appealed=sum(paths[k]["appealed"] for k in BINARY))
    gross=sum(flips.values())
    signed=flips["denied"]-flips["approved"]
    nonbinary=sum(paths["approved"]["final"][s] for s in ("withdrawn","other"))
    final=paths["approved"]["not_appealed"]+sum(paths[k]["final"]["approved"] for k in BINARY)
    assert final-initial["approved"]==signed-nonbinary
    return dict(totals=totals, rows=rows, gross_binary_flip=gross,
                signed_binary_approval_change=signed, nonbinary_loss_of_approval=nonbinary,
                carry_forward_final_approvals=final,
                carry_forward_net_approval_change=final-initial["approved"],
                pooled_binary_flip_rates={k:str(F(gross,v)) for k,v in totals.items()},
                discrepancy=dict(denied_terminal_sum=sum(paths["denied"]["final"].values()),
                                 denied_header=paths["denied"]["appealed"],excess=20),
                rounding_sensitivity=sensitivity(paths["denied"],fixture["denied_final_percent"],
                                                 paths["approved"],flips["approved"]))


def replay(path=DATA, html=None, figure=None):
    if (html is None)!=(figure is None):
        raise ValueError("supply both official sources or neither")
    fixture=json.loads(Path(path).read_bytes())
    for file,key in ((html,"html_sha256"),(figure,"figure_sha256")):
        if file is not None and sha256(Path(file).read_bytes()).hexdigest()!=fixture["source"][key]:
            raise ValueError(f"{key} mismatch")
    return analyze(fixture)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--html",type=Path)
    cli.add_argument("--figure",type=Path)
    args=cli.parse_args()
    print(json.dumps(replay(html=args.html,figure=args.figure),indent=2))
