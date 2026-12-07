"""Opt-in three-place experiment: choose B-first or direct C before exit."""
import argparse
from collections import Counter
from fractions import Fraction as F
from itertools import product
import json
from pathlib import Path

PROBS = tuple(map(F, ('0','1/2','3/5','2/3','3/4','1')))
LOSSES = tuple(map(F, ('2','7/2','8')))
CLOCKS = ('early','late')
MENUS = ('choice','no_direct')


def choose(p, b, c, hold, price, clock, menu, priority):
    """Expected utility for staying, immediate C or committed first hold B."""
    budget = 100 if clock=='early' else 100-hold
    fallback = 'C' if price<=budget and c>0 else 'A'
    direct = c if price<=100 and menu=='choice' else None
    hold_value = p*b + (1-p)*(c if fallback=='C' else 0)
    values = {'stay':F(0),'hold':hold_value,'direct':direct}
    rank = ('stay',priority,'direct' if priority=='hold' else 'hold')
    plan = max((x for x in rank if values[x] is not None),key=values.__getitem__)
    paths = {'stay':['A','A'],'hold':['B',fallback],'direct':['C','C']}[plan]
    expected_exit = p*int(paths[0]!='A')+(1-p)*int(paths[1]!='A')
    return dict(values=values,plan=plan,paths=paths,exit=expected_exit,utility=values[plan])


def pairing(p,b,c,hold,price,premium,loss,priority):
    outcomes={}
    for menu in MENUS:
        for clock in CLOCKS:
            a = choose(p,b-premium,c-premium,hold,price,clock,menu,priority)
            e = choose(p,b,c,hold,price,clock,menu,priority)
            outcomes[f'{menu}_{clock}']=dict(restraint=a,extraction=e,
                                           margin=3-loss*(e['exit']-a['exit']))
    return dict(p=p,b=b,c=c,hold=hold,price=price,premium=premium,loss=loss,
                priority=priority,outcomes=outcomes)


def sign(x):
    return 'extract' if x>0 else 'restrain' if x<0 else 'tie'


def report():
    transitions={m:Counter() for m in MENUS}
    switching={m:{pol:0 for pol in ('restraint','extraction')} for m in MENUS}
    counts=Counter()
    rows=[]
    for hold,price,p,b,c,premium,loss,priority in product(
        (0,40),(60,80,120),PROBS,(3,6,8),(2,4),(0,2,8),LOSSES,('direct','hold')):
        row=pairing(p,b,c,hold,price,premium,loss,priority)
        rows.append(row)
        s=row['outcomes']
        for menu in MENUS:
            e,l=(s[f'{menu}_{clock}'] for clock in CLOCKS)
            transitions[menu][f"{sign(e['margin'])}->{sign(l['margin'])}"]+=1
            for pol in ('restraint','extraction'):
                switching[menu][pol]+=int(e[pol]['plan']!=l[pol]['plan'])
        ce,cl=(s[f'choice_{k}']['extraction']['exit'] for k in CLOCKS)
        re,rl=(s[f'no_direct_{k}']['extraction']['exit'] for k in CLOCKS)
        counts['choice_no_loss_when_restricted_loses']+=int(ce==cl and re>rl)
        counts['choice_retains_extraction_loss']+=int(ce>cl)
        counts['choice_exit_increases_when_late']+=int(ce<cl)
    return dict(rows=len(rows),transitions=transitions,switching=switching,counts=counts), rows


def encode(summary, rows):
    return ''.join(json.dumps(x,default=str,sort_keys=True,separators=(',',':'))+'\n'
                   for x in [summary,*rows])


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,required=True)
    arg=parser.parse_args()
    arg.output.write_text(encode(*report()),encoding='utf-8')
