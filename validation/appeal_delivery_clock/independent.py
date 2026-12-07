"""Enumerate all deadline decision policies independently and verify the assay."""
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).parent
STATES = (False, True)
ACTIONS = ("A", "B")
PROBS = tuple(Fraction(x) for x in ("0", "1/4", "1/3", "2/5", "1/2", "1"))


def transition(action, state, draw_tick, loss, repair):
    """Literal calendar: no action after tick 1, no portable local order."""
    residence, service, implemented_at = "A", False, None
    for tick in (1, 2):
        if tick == draw_tick and state and residence == "A":
            service, implemented_at = True, tick
        if tick == 1 and action == "B":
            residence, service, implemented_at = "B", False, None
    if residence == "B":
        return (1, 0, 0, None, 4, loss)
    if service:
        return (0, 1, 0, implemented_at, 10, repair)
    return (0, 0, 1, None, 0, 0)


def optimize(p, draw_tick, loss, repair, gain, tie):
    weights = (1-p, p)
    alternatives = {(state, act): transition(act, state, draw_tick, loss, repair)
                    for state, act in product(STATES, ACTIONS)}
    menus = tuple(product(ACTIONS, repeat=2)) if draw_tick == 1 else (("A", "A"), ("B", "B"))
    def payoff(plan):
        return sum(w * alternatives[s,a][4] for w,s,a in zip(weights,STATES,plan))
    opt = [plan for plan in menus if payoff(plan) == max(map(payoff, menus))]
    if draw_tick == 1:
        # Preserve optimally chosen actions even in counterfactual branches
        # of probability zero, by requiring conditional optimality in each.
        opt = [plan for plan in opt if all(
            alternatives[s,a][4] == max(alternatives[s,m][4] for m in ACTIONS)
            for s,a in zip(STATES,plan))]
        assert len(opt) == 1
        decision = opt[0]
    else:
        pick = ("B","B") if tie == "exit" else ("A","A")
        decision = pick if pick in opt else opt[0]
    settled = []
    for state, weight, action in zip(STATES, weights, decision):
        left, delivered, missed, tick, utility, consequence = alternatives[state,action]
        assert left + delivered + missed == 1
        assert (tick is None) == (not delivered)
        action_name = "exit" if left else ("stay_after_delivery" if draw_tick == 1 else "await")
        settled.append(dict(latent_success=state, weight=str(weight), decision=action_name,
           exit=left, implemented=delivered, no_service_or_exit=missed,
           delivered_tick=tick, resident_value=utility, owner_consequence=consequence))
    expectations = {k:sum(weight*b[k] for weight,b in zip(weights,settled))
                    for k in ("exit","implemented","no_service_or_exit",
                              "resident_value","owner_consequence")}
    assert expectations["exit"]+expectations["implemented"]+expectations["no_service_or_exit"] == 1
    assert expectations["resident_value"] == max(map(payoff,menus))
    margin = gain - expectations["owner_consequence"]
    return dict(order_tick=0, delivery_draw_tick=draw_tick, outside_deadline=1,
                branches=settled, **{k:str(v) for k,v in expectations.items()},
                owner_margin=str(margin),
                owner_choice="extract" if margin>0 else "restrain" if margin<0 else "tie")


def independent(path=HERE/"report.json.gz"):
    with gzip.open(path,"rt",encoding="utf-8") as file:
        report=json.load(file)
    assert set(report)=={"schema","restraint","rows"}
    assert report["schema"]=="institutional-lab/appeal-delivery-clock/v1"
    assert report["restraint"]==dict(extraction=False,order=False,exit=0,implemented=0,
                                  incremental_resident_value=0,incremental_owner_payoff=0)
    grid=tuple(product(PROBS,(-2,0,6),(0,2,6,10),(0,5,6,7,9),("exit","await")))
    assert len(report["rows"])==len(grid)==720
    checked={}
    for observed,(p,loss,repair,gain,tie) in zip(report["rows"],grid):
        early=optimize(p,1,loss,repair,gain,tie)
        late=optimize(p,2,loss,repair,gain,tie)
        effect={k: str(Fraction(early[k])-Fraction(late[k])) for k in
                ("exit","implemented","resident_value","owner_consequence","owner_margin")}
        assert observed==dict(p=str(p),loss=loss,repair=repair,gain=gain,resident_tie=tie,
                              early=early,late=late,effect=effect)
        comp=Fraction(effect["owner_consequence"])
        if late["branches"][0]["decision"]=="exit":
            assert comp==p*(repair-loss)
        else:
            assert comp==(1-p)*loss
            assert effect["implemented"]=="0"
        assert Fraction(effect["resident_value"])>=0
        checked[p,loss,repair,gain,tie]=observed
    for (p,l,r,g,t),direction in (
        ((Fraction(1,3),6,2,5,"exit"),("extract","restrain")),
        ((Fraction(1,3),6,10,7,"exit"),("restrain","extract")),
    ):
        row=checked[p,l,r,g,t]
        assert (row["early"]["owner_choice"],row["late"]["owner_choice"])==direction
    a=checked[Fraction(2,5),6,2,5,"exit"]["late"]
    b=checked[Fraction(2,5),6,2,5,"await"]["late"]
    assert a["resident_value"]==b["resident_value"]=="4"
    assert a["exit"]=="1" and b["exit"]=="0" and b["implemented"]=="2/5"
    print("Independent event-clock policy replay: 720 matched rows; 2880 branches; exact decisions, clocks and conservation.")
    print("Canonical report gzip SHA256:",sha256(path.read_bytes()).hexdigest())


if __name__=="__main__":
    independent()
