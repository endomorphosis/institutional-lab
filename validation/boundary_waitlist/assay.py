"""Fix terminal identities and compare the time path of two queue policies."""
from fractions import Fraction as F
import json
from collections import Counter

from institutional_lab.boundary_waitlist import Application, Queue, advance_waitlist
from validation.boundary_refill.assay import OPEN, CAP, RATE, snapshot

DISCOUNTS = (F(1), F(9,10), F(1,2))


def run(policy, reuse, *, weak_offer_at_two=False):
    state, queue = OPEN, Queue()
    windows = []
    for t in range(1,4):
        ids = (f"r{t}",) if policy == "extract" else ()
        new = (Application(f"e{t}","focal",3,1),) if t <= 2 else ()
        offer = 0 if weak_offer_at_two and t == 2 else 1
        state, queue, moves, result = advance_waitlist(
            state,CAP,queue,dict.fromkeys(CAP,offer),exits=ids,submitted=new,
            reuse_vacancies=reuse)
        n = sum(p.site=="focal" for p in state.people)
        windows.append(dict(focal=n, receipts=RATE[policy]*n, moves=moves,
                            applications=[a.person for a in new], offer=offer,
                            decisions=result, pending=[a.person for a in queue.pending],
                            locations=dict(snapshot(state))))
    end = dict(locations=dict(snapshot(state)), liquid={p.id:p.liquid for p in state.people},
               spending=state.spending, pending=[a.person for a in queue.pending])
    gross = Counter(m["result"] for w in windows for m in w["moves"]
                    if m["result"] in ("admitted","exit"))
    return dict(windows=windows, final=end, gross=dict(gross))


def values(arm,d):
    return sum(d**t*w["receipts"] for t,w in enumerate(arm["windows"]))


def evaluate():
    base=run("reform",False)
    immediate, waiting, withdrawn = (run("extract",True),run("extract",False),
                                      run("extract",False,weak_offer_at_two=True))
    if immediate["final"]!=waiting["final"] or immediate["gross"]!=waiting["gross"]:
        raise ArithmeticError("Terminal parity required for the timing contrast")
    contrasts=[]
    for d in DISCOUNTS:
        rec, now, delay=(values(a,d) for a in (base,immediate,waiting))
        denom = sum(d**t*w["focal"] for t,w in enumerate(waiting["windows"]))
        contrasts.append(dict(discount=d, immediate_gap=now-rec, waitlist_gap=delay-rec,
                              waitlist_premium_at_tie=rec/denom-1))
    return dict(schema="institutional-lab/outside-waitlist-timing/v1", unit="synthetic person",
                arms=dict(reform=base, immediate=immediate, waitlist=waiting,
                          waitlist_weak_offer=withdrawn), contrasts=contrasts)


if __name__ == "__main__":
    print(json.dumps(evaluate(),indent=2,sort_keys=True,default=str))
