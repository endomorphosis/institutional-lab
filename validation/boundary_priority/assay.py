"""Exhaustive choice of admission order over one synthetic applicant pool."""
from fractions import Fraction as F
from itertools import permutations
import json

from institutional_lab.boundary_levy import settle
from institutional_lab.boundary_waitlist import Application, Queue, advance_waitlist
from validation.boundary_fiscal_mix.assay import WORLD
from validation.boundary_refill.assay import CAP, snapshot

ATTRIBUTES = {"e1":(48,1), "e2":(36,2), "e3":(16,9), "e4":(8,8)}


def run(priority, *, extract):
    world, queue = WORLD, Queue()
    bases = {p.id: ATTRIBUTES.get(p.id,(40,0))[0] for p in world.people}
    cash, tax = dict.fromkeys(bases,40), dict.fromkeys(CAP,0)
    rates = dict(tax,focal=F(1,4) if extract else F(1,5))
    flow = []
    for t in range(1,4):
        apps = tuple(Application(pid,"focal",3,1) for pid in priority) if t==1 else ()
        exits = (f"r{t}",) if extract else ()
        world,queue,moves,decisions = advance_waitlist(
            world,CAP,queue,dict.fromkeys(CAP,1),submitted=apps,exits=exits)
        residents = dict(snapshot(world))
        cash,tax,journal = settle(residents,bases,cash,tax,rates)
        admitted = [m["id"] for m in moves if m["result"]=="admitted"]
        flow.append(dict(t=t, admitted=admitted, exits=len(exits),
                         focal_count=sum(s=="focal" for s in residents.values()),
                         access=sum(ATTRIBUTES[i][1] for i in ATTRIBUTES if residents[i]=="focal"),
                         total_focal_cash=tax["focal"],
                         transport_spending=world.spending,
                         payments={j["person"]:j["paid"] for j in journal
                                   if j["recipient"]=="focal" and j["paid"]},
                         queue=[a.person for a in queue.pending], decisions=decisions))
    return dict(priority=list(priority), cash=tax["focal"],
                access=sum(w["access"] for w in flow), flow=flow)


def best(rows, access_floor=0):
    eligible = [r for r in rows if r["access"]>=access_floor]
    if not eligible:
        return dict(cash=None, priorities=[])
    cash = max(r["cash"] for r in eligible)
    return dict(cash=cash, priorities=[r["priority"] for r in eligible if r["cash"]==cash])


def pareto(rows):
    return [r["priority"] for r in rows if not any(
        q["cash"]>=r["cash"] and q["access"]>=r["access"]
        and (q["cash"]>r["cash"] or q["access"]>r["access"]) for q in rows)]


def evaluate():
    base = run(tuple(ATTRIBUTES),extract=False)
    traces = [run(p,extract=True) for p in permutations(ATTRIBUTES)]
    if any([w["focal_count"] for w in r["flow"]]!=[4]*3
           or any([w["exits"],len(w["admitted"])] != [1,1] for w in r["flow"]) for r in traces):
        raise ArithmeticError("Priority altered the compared headcount paths")
    rows = [{k:r[k] for k in ("cash","access","priority")} for r in traces]
    options = {str(floor):best(rows,floor) for floor in (0,32,37,38,41,46)}
    for record in options.values():
        a = record["cash"]
        record["choice"] = ("reform_only_feasible" if a is None else
                            "extract" if a>base["cash"] else "reform" if a<base["cash"] else "tie")
    selected = {tuple(p) for o in options.values() for p in o["priorities"]}
    return dict(schema="institutional-lab/synthetic-boundary-priority/v1",
                attributes={i:dict(levy_base=b,per_window_access_score=g) for i,(b,g) in ATTRIBUTES.items()},
                base=base, all_priorities=rows, conditional_access_floors=options,
                pareto_priorities=pareto(rows),
                selected_traces=[r for r in traces if tuple(r["priority"]) in selected])


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,sort_keys=True,default=str))
