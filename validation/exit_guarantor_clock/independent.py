"""Reconstruct liquidity laws by finite draws and route deposits on a tick clock."""
from collections import Counter, defaultdict
from fractions import Fraction
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).parent
LOCK = "85b097186601653a15d9299bc77ba7ccf9821cd773e63111f0e5ba18cf774c0c"
PARAMS = (
    (Fraction(1,4),Fraction(1,2),Fraction(3,4)),
    (Fraction(1,4),Fraction(1,2),Fraction(3,4)),
    ("low","independent","high"),
    (2,4),(-4,0,4),
    tuple(map(Fraction,("1/4","3/4","1","3/2","2","5/2","3"))),
)
STATES = tuple(product((0,1), repeat=2))


def urn(p1,p2,rule):
    """Literal 16 equally likely tickets, with intersections fixed by law."""
    k1,k2 = int(16*p1),int(16*p2)
    if rule == "independent":
        return Counter((int(a < k1//4),int(b < k2//4))
                       for a,b in product(range(4),repeat=2))
    first = set(range(k1))
    second = set(range(k2)) if rule == "high" else set(range(16-k2,16))
    return Counter((int(i in first),int(i in second)) for i in range(16))


def events(liquid1,liquid2,bridge_tick):
    """A B completion creates a payment only at arrival; an expired C never moves."""
    move1, move2 = 0, 0
    funded = bool(liquid2)
    notices = []
    for tick in (1,2,3):
        if tick == 1 and liquid1:
            move1 = 1
            if not funded:
                notices.append(bridge_tick)
        if tick in notices and tick <= 2:
            funded = True
        if tick == 2 and funded:
            move2 = 1
    assert move1 == liquid1 and move2 >= liquid2
    return move1,move2


def arm(draws,branches,losses,gain):
    weights={s:Fraction(draws[s],16) for s in STATES}
    exit_mass=sum(weights[s]*sum(branches[s]) for s in STATES)
    losses_mass=sum(weights[s]*sum(a*b for a,b in zip(branches[s],losses)) for s in STATES)
    edge=gain-losses_mass
    return dict(exits=str(exit_mass),loss=str(losses_mass),margin=str(edge),
                decision="extract" if edge>0 else "restrain" if edge<0 else "tie")


def independent(path=HERE/"report.json.gz"):
    assert sha256(path.with_name("DESIGN.md").read_bytes()).hexdigest()==LOCK
    with gzip.open(path,"rt",encoding="utf-8") as file:
        report=json.load(file)
    assert set(report)=={"schema","design_sha256","rows","summary"}
    assert report["schema"]=="exit-guarantor-clock-v1"
    assert report["design_sha256"]==LOCK
    movement=Counter()
    decisions=defaultdict(set)
    margins=defaultdict(dict)
    built={}
    for p1,p2,law,l1,l2,gain in product(*PARAMS):
        draw=urn(p1,p2,law)
        assert sum(draw.values())==16 and sum(draw[1,b] for b in (0,1)) == 16*p1
        assert sum(draw[a,1] for a in (0,1)) == 16*p2
        q=Fraction(draw[1,1],16)
        witnesses={t:{s:events(*s,t) for s in STATES} for t in (2,3)}
        fast=arm(draw,witnesses[2],(l1,l2),gain)
        slow=arm(draw,witnesses[3],(l1,l2),gain)
        extra=sum(Fraction(draw[s],16)*(witnesses[2][s][1]-witnesses[3][s][1]) for s in STATES)
        assert extra==Fraction(draw[1,0],16)
        assert Fraction(fast["loss"])-Fraction(slow["loss"])==extra*l2
        transition=slow["decision"]+"->"+fast["decision"]
        movement[transition]+=1
        decisions[p1,p2,l1,l2,gain].add(fast["decision"])
        margins[p1,p2,l1,l2,gain][law]=(q,Fraction(fast["margin"]),fast["decision"])
        row=dict(p1=str(p1),p2=str(p2),law=law,q=str(q),l1=l1,l2=l2,g=str(gain),
                 branches=[[*s,str(Fraction(draw[s],16)),*witnesses[2][s],*witnesses[3][s]]
                           for s in STATES],
                 early=fast,late=slow,extra=str(extra),movement=transition)
        built[(str(p1),str(p2),law,l1,l2,str(gain))]=row
    assert len(built)==len(report["rows"])==1134
    for row in report["rows"]:
        key=tuple(row[k] for k in ("p1","p2","law","l1","l2","g"))
        want=built.pop(key)
        assert want==row, (key,want,row)
    assert not built
    support=Counter("+".join(sorted(v)) for v in decisions.values())
    assert len(decisions)==378
    continuum=Counter()
    for points in margins.values():
        qa,ma,da=points["low"]
        qx,mx,dx=points["independent"]
        qb,mb,db=points["high"]
        assert qa <= qx <= qb
        if qb>qa:
            x=(qx-qa)/(qb-qa)
            assert mx==(1-x)*ma+x*mb
        else:
            assert ma==mx==mb
        attainable={da,db}
        if ma*mb<0:
            # Explicit mixing probability, not a rank cutoff or approximate tie.
            weight=-ma/(mb-ma)
            assert 0<weight<1 and (1-weight)*ma+weight*mb==0
            attainable.add("tie")
        assert dx in attainable
        continuum["+".join(sorted(attainable))]+=1
    assert report["summary"]==dict(movement=dict(movement),early_identification=dict(support),
                                   early_continuous_identification=dict(continuum))
    print("Independent finite-urn and payment-clock replay: 1134 rows; 4536 branch comparisons; 378 dependence groups.")
    print("Exact report gzip SHA256:",sha256(path.read_bytes()).hexdigest())


if __name__=="__main__":
    independent()
