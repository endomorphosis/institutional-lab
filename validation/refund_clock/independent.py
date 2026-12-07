"""Reproduce the refund-clock assay with a literal cash-account event loop."""
import argparse
from collections import Counter
import gzip
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


CLOCKS = ((11,11),(11,12),(11,13),(13,13))
WANTS = ((False,False),(False,True),(True,True))
CASES = tuple(product((0,20,40),(40,60,80,100,120),(False,True),(False,True),
                      WANTS,(0,2,3,5)))


def accounting(hold, price, offered, inclusive, wishes, loss, clock):
    postal, credit = clock
    result=[]
    stop=12 if inclusive else 11
    for want in wishes:
        wallet, frozen, paid=100,0,0
        for day in range(stop+1):
            if day==0:
                wallet -= hold
                frozen += hold
                assert wallet + frozen == 100
            if hold and day==credit:
                assert day>=postal>9
                wallet += frozen
                frozen = 0
            if day==stop:
                before = wallet
                if want and offered and wallet >= price:
                    wallet -= price
                    paid += price
            assert wallet+frozen+paid==100
        assert paid in (0,price) and wallet>=0
        result.append((before,frozen,paid,wallet))
    clean, extract = result
    assert clean[:2]==extract[:2]
    choices = [bool(r[2]) for r in result]
    return dict(notice=9 if hold else None,dispatch=9 if hold else None,
                postal=postal if hold else None,spendable=credit if hold else None,
                full_refund=hold,outstanding=clean[1],available=clean[0],
                affordable=clean[0]>=price,exit=choices,
                paid=[r[2] for r in result],remaining=[r[3] for r in result],
                margin=3-loss*(choices[1]-choices[0]))


def decision(margin):
    return "extract" if margin>0 else "restrain" if margin<0 else "tie"


def independent(report):
    with gzip.open(report,"rt",encoding="utf-8") as file:
        header=json.loads(next(file))
        rows=[json.loads(line) for line in file]
    assert len(rows)==len(CASES)==720
    transitions=Counter()
    cash_changes=[0,0]
    exit_changes=[0,0]
    for observed,(hold, price, offer, inclusive, desires, loss) in zip(rows,CASES):
        scenarios=[accounting(hold,price,offer,inclusive,desires,loss,c) for c in CLOCKS]
        assert observed==dict(hold=hold,price=price,offered=offer,inclusive=inclusive,
                              wants=list(desires),loss=loss,scenarios=scenarios)
        first,at,slow,postal_slow=scenarios
        expected = 100-hold < price <= 100
        assert (first["affordable"] != slow["affordable"]) == expected
        assert first["postal"]==slow["postal"]
        for k in ("outstanding","available","affordable","exit","paid","remaining","margin"):
            assert slow[k]==postal_slow[k], k
            assert at[k]==(first if inclusive else slow)[k], k
        early_decision,late_decision=map(decision,(first["margin"],slow["margin"]))
        assert not(early_decision=="extract" and late_decision=="restrain")
        transitions[early_decision+"->"+late_decision]+=1
        for i,k in enumerate(("available","affordable")):
            cash_changes[i]+=first[k]!=slow[k]
        for i in range(2):
            changed = first["exit"][i]!=slow["exit"][i]
            assert changed==(expected and offer and desires[i])
            exit_changes[i]+=changed
    assert header==dict(wallet=100,rent=160,gain=3,deadline=12,clocks=list(map(list,CLOCKS)),
                        summary=dict(before_to_late_transitions=dict(transitions),
                                     cash_changes=cash_changes,exit_changes=exit_changes))
    print("Independent cash event replay: 720 paired settings; 2880 clocks; 5760 origin-action paths.")
    print("Exact report gzip SHA256:",sha256(report.read_bytes()).hexdigest())


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report",type=Path,required=True)
    independent(p.parse_args().report)
