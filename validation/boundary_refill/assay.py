"""Paired miniature open-world controls: entrant availability and vacancy timing."""
from fractions import Fraction
import json

from institutional_lab.boundary_mobility import Person, World, Window, advance
from institutional_lab.open_endpoint_observer import OUTSIDE, observe

CAP = dict(focal=4, neighbor_a=2, neighbor_b=2)
OPEN = World(tuple(Person(i,s,2) for s, ids in (
    ("focal", ("r1","r2","r3","r4")), ("neighbor_a", ("a1","a2")),
    ("neighbor_b", ("b1","b2")), (OUTSIDE, ("e1","e2"))) for i in ids))
RATE = {"reform": Fraction(1), "extract": Fraction(5,4)}


def snapshot(world):
    return [(p.id,p.site) for p in world.people]


def run(policy, arrival_profile, reuse):
    world = OPEN
    timeline, receipts = [], Fraction(0)
    for t in range(1,4):
        x = (f"r{t}",) if policy == "extract" else ()
        apps = ((f"e{t}","focal"),) if t <= arrival_profile else ()
        world, events = advance(world, CAP, Window(x, apps), reuse_vacancies=reuse)
        focal = sum(p.site == "focal" for p in world.people)
        flow_in = sum(e["result"] == "admitted" for e in events)
        flow_out = sum(e["result"] == "exit" for e in events)
        factual = focal*RATE[policy]
        receipts += factual
        timeline.append(dict(t=t, focal=focal, gross_arrivals=flow_in, gross_departures=flow_out,
                             modeled_receipts=factual, spending=world.spending, movements=events,
                             locations=dict(snapshot(world)), opening_outside_applicants=len(apps)))
    observed = observe(CAP,snapshot(OPEN),snapshot(world), unit_kind="simulated_person")
    return dict(policy=policy, flow=timeline, total_modeled_receipts=receipts, endpoint=observed)


def evaluate():
    contrasts = []
    for mode, apps, reuse in (("no_outside_applications",0,True),
                              ("finite_pool_in_window_refill",2,True),
                              ("same_applications_no_in_window_refill",2,False)):
        arms = [run(policy,apps,reuse) for policy in RATE]
        advantage = arms[1]["total_modeled_receipts"]-arms[0]["total_modeled_receipts"]
        contrasts.append(dict(mode=mode, application_windows=apps, immediate_refill=reuse, arms=arms,
                              extraction_receipt_advantage=advantage,
                              owner_choice="extract" if advantage>0 else "reform" if advantage<0 else "tie"))
    return dict(schema="institutional-lab/open-boundary-refill/v1",
                units="synthetic persons and liquid units; no calendar mapping",
                capacities=CAP, rates=RATE, contrasts=contrasts)


if __name__ == "__main__":
    print(json.dumps(evaluate(),indent=2,sort_keys=True,default=str))
