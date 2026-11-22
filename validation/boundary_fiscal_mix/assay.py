"""Paired collections with identical movement paths but different entrant bases."""
from fractions import Fraction as F
import json

from institutional_lab.boundary_levy import settle
from institutional_lab.boundary_mobility import OUTSIDE, Person, Window, World, advance
from validation.boundary_refill.assay import OPEN, CAP, snapshot

WORLD = World(OPEN.people+(Person("e3",OUTSIDE,2),Person("e4",OUTSIDE,2)))


def run(extract, low_entrant_base):
    world = WORLD
    schedule = (20,20,40,40) if low_entrant_base else (40,40,20,20)
    bases = dict.fromkeys((p.id for p in world.people),40)
    bases.update(zip(("e1","e2","e3","e4"),schedule,strict=True))
    cash, recipient_cash = dict.fromkeys(bases,32),dict.fromkeys(CAP,0)
    rates = dict.fromkeys(CAP,F(0))
    rates["focal"] = F(1,4) if extract else F(1,5)
    flow = []
    for t in range(1,4):
        x = (f"r{t}",) if extract else ()
        incoming = ((f"e{t}","focal"),) if t <= 2 else ()
        world,moves = advance(world,CAP,Window(x,incoming))
        locations = dict(snapshot(world))
        previous = recipient_cash["focal"]
        cash, recipient_cash, journal = settle(locations,bases,cash,recipient_cash,rates)
        flow.append(dict(locations=locations,moves=moves,transport_spending=world.spending,
                         net_collected=recipient_cash["focal"]-previous,journal=journal))
    return dict(extract=extract,bases=bases,flow=flow,rates=rates,
                remaining_fiscal_cash=cash,collections=recipient_cash)


def evaluate():
    arms={}
    contrasts={}
    for label,is_low in (("equal_entrant_base",False),("lower_entrant_base",True)):
        reform,extract = run(False,is_low),run(True,is_low)
        arms[label] = dict(reform=reform,extract=extract)
        gap=extract["collections"]["focal"]-reform["collections"]["focal"]
        contrasts[label]=dict(extraction_cash_advantage=gap,choice="extract" if gap>0 else
                              "reform" if gap<0 else "tie")
    for k in ("reform","extract"):
        a,b=(arms[n][k] for n in arms)
        if (sorted(a["bases"].values())!=sorted(b["bases"].values())
                or any((x["locations"],x["moves"],x["transport_spending"])
                       !=(y["locations"],y["moves"],y["transport_spending"])
                       for x,y in zip(a["flow"],b["flow"],strict=True))):
            raise ArithmeticError("Profile swap altered opening total or mobility")
    return dict(schema="institutional-lab/boundary-fiscal-mix/v1",opening_cash_per_person=32,
                unit="synthetic money, assessed bases not observed incomes",arms=arms,contrasts=contrasts)


if __name__=="__main__":
    print(json.dumps(evaluate(),indent=2,sort_keys=True,default=str))
