"""One-way shadow-entry bridge from a paired integrated-world decision snapshot."""
import json
from pathlib import Path

from institutional_lab.boundary_mobility import World, Person, OUTSIDE
from institutional_lab.boundary_waitlist import Application, Queue, advance_waitlist
from validation.diversion_signal_swap.assay import run, pair_rows

SOURCE = Path(__file__).resolve().parents[1]/"diversion_signal_swap"/"report.json"
SIGNALS = ("all", "nonexecutive")


def score(rows):
    if (not rows or len({r["pid"] for r in rows})!=len(rows)
            or any(r["tick"]!=1 or r["scope"]!="decision_before_migration"
                   or type(r["stock_change"]) is not int or type(r["executive"]) is not bool
                   or type(r["group"]) is not int or not 0<=r["group"]<=2
                   for r in rows)):
        raise ValueError("Require one opening decision snapshot with distinct identities")
    focal = [r for r in rows if r["group"]==0]
    if not focal or not any(not r["executive"] for r in focal):
        raise ValueError("Need nonexecutive focal support")
    components = [[r["pid"],r["executive"],r["stock_change"]] for r in focal]
    return components, dict(all=sum(n for _,_,n in components),
                            nonexecutive=sum(n for _,executive,n in components if not executive))


def shadow(offer, slots):
    people = World(tuple(Person(f"shadow_{i}",OUTSIDE,2) for i in range(3)))
    apps = tuple(Application(p.id,"focal",1,i) for i,p in enumerate(people.people))
    end, queue, moves, decisions = advance_waitlist(
        people,{"focal":slots,"neighbor_a":0,"neighbor_b":0},Queue(),
        {"focal":offer,"neighbor_a":0,"neighbor_b":0},submitted=apps)
    if queue.pending or set(decisions)!=set(p.id for p in people.people):
        raise ArithmeticError("One-window shadow queue must close")
    return dict(willing=[p.id for p in people.people if decisions[p.id]!="withdrawn_offer"],
                admitted=[m["id"] for m in moves if m["result"]=="admitted"],
                decisions=decisions, spending=end.spending)


def evaluate():
    data = json.loads(SOURCE.read_text())
    states = []
    for trial in data["states"]:
        seed, env = trial["seed"],trial["environment"]
        a, s0 = run(seed,env,False)
        b, s1 = run(seed,env,True)
        if (a,b)!=(trial["cells"][0],trial["cells"][3]):
            raise ArithmeticError("Integrated-world replay differs from pinned trace")
        s1 = pair_rows(s0,s1)
        components0, baseline = score(s0)
        components1, current = score(s1)
        modes = {}
        for name in SIGNALS:
            delta = current[name]-baseline[name]
            modes[name]=dict(shock=delta,slots=[dict(capacity=n,control=shadow(0,n),
                                                    requested=shadow(delta,n)) for n in (0,1,2)])
        native_flows = dict(control=a["flow"],requested=b["flow"])
        gross = {label:dict(focal_departures=sum(len(ids) for i,j,ids in flow if i==0),
                            focal_arrivals=sum(len(ids) for i,j,ids in flow if j==0))
                 for label,flow in native_flows.items()}
        states.append(dict(seed=seed,environment=env,components=[components0,components1],
                           baseline=baseline,requested=current,native=native_flows,
                           native_gross=gross,shadow=modes))
    totals = {}
    for mode in SIGNALS:
        totals[mode] = {}
        for n in (0,1,2):
            pairs = [s["shadow"][mode]["slots"][n] for s in states]
            totals[mode][str(n)]={x:sum(len(d["requested"][x])-len(d["control"][x]) for d in pairs)
                                  for x in ("willing","admitted")}
    return dict(schema="institutional-lab/native-outside-signal/v1",
                scope="outside residents in separate shadow ledger; no native admission or update",
                thresholds=[0,1,2],states=states,additional_shadow_events=totals)


def render(report):
    # One record per matched pair keeps the retained trace compact.
    metadata = {k:v for k,v in report.items() if k!="states"}
    head = json.dumps(metadata,indent=2,sort_keys=True).removesuffix("\n}")
    rows = ",\n".join("    "+json.dumps(row,sort_keys=True,separators=(",",":"))
                       for row in report["states"])
    return head+',\n  "states": [\n'+rows+"\n  ]\n}"


if __name__=="__main__":
    print(render(evaluate()))
