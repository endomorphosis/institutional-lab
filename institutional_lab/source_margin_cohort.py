"""Exact stock-margin apportionment with explicitly synthetic ownership."""
from fractions import Fraction as F
from .shared_exit_game import _exact
from .empirical_exit_game import _hash,_jsonable

STATES=('E','U','N')


def hamilton(shares,n):
    if type(n) is not int or not 0<=n<=100:raise ValueError('integer apportionment size in [0,100] required')
    if type(shares) not in (list,tuple) or len(shares)!=3:raise ValueError('three exact state shares required')
    shares=tuple(_exact(v,'state share',128) for v in shares)
    if min(shares)<0 or sum(shares)!=1:raise ValueError('normalized nonnegative shares required')
    quota=[n*p for p in shares];counts=[q.numerator//q.denominator for q in quota]
    order=sorted(range(3),key=lambda i:(-(quota[i]-counts[i]),i))
    for i in order[:n-sum(counts)]:counts[i]+=1
    return tuple(counts)


def construct_cohorts(stock_counts, *, n=100):
    if type(n) is not int or not 2<=n<=100 or n%2:raise ValueError('even cohort size in [2,100] required')
    if type(stock_counts) not in (list,tuple) or len(stock_counts)!=3:raise ValueError('three exact E/U/N stock masses required')
    stocks=tuple(_exact(v,'stock mass',64) for v in stock_counts)
    if min(stocks)<0 or sum(stocks)<=0:raise ValueError('nonnegative stock masses and positive total required')
    shares=tuple(v/sum(stocks) for v in stocks);counts=hamilton(shares,n)
    balanced=hamilton(tuple(F(c,n) for c in counts),n//2)
    assortative=[];slots=n//2
    for count in counts:
        take=min(count,slots);assortative.append(take);slots-=take
    # Identity and priority precede ownership. Round-robin state traversal is explicit.
    base=[]
    for j in range(max(counts)):
        for state,count in zip(STATES,counts):
            if j<count:base.append(dict(id=f'{state}_{j}',labor_state=state,priority=len(base),affordable=True,demand_H=False,demand_D=True))
    cases={}
    for name,owner0_counts in (('balanced',balanced),('assortative',assortative)):
        records=[]
        for record in base:
            state=record['labor_state'];i=STATES.index(state);j=int(record['id'].split('_')[1]);quota=owner0_counts[i]
            if name=='balanced':
                # Even indices first, then odd; for half-state quotas this alternates owners.
                allocation_order=list(range(0,counts[i],2))+list(range(1,counts[i],2))
                owner=0 if j in allocation_order[:quota] else 1
            else:owner=0 if j<quota else 1
            records.append(dict(record,owner=owner))
        actual=[[sum(r['owner']==owner and r['labor_state']==state for r in records) for state in STATES] for owner in (0,1)]
        if any(sum(row)!=n//2 for row in actual) or any(sum(row[i] for row in actual)!=counts[i] for i in range(3)):raise ValueError('ownership margin conservation failure')
        cases[name]=dict(residents=records,owner_by_state_counts=actual,resident_sha256=_hash(records))
    return _jsonable(dict(schema='institutional-lab/source-margin-cohort/v1',stock_masses=stocks,exact_stock_shares=shares,n=n,integer_state_counts=counts,
        cases=cases,priority_roster_sha256=_hash(base),
        conventions=['Hamilton largest remainder with E/U/N tie order. Integer apportionment approximates stock shares, not conditional flow shares.',
            'Balanced ownership splits each integer state count as evenly as possible; odd residuals use the same Hamilton tie order.',
            'Assortative owner 0 fills slots in fixed E/U/N order; owner labels and state ordering are stipulated, not fitted or optimized.',
            'Round-robin E/U/N priorities and IDs precede ownership and stay fixed. Balanced even-index ownership still induces a declared priority association; no random independence claim.',
            'All baseline residents are affordable and D-only demand. Neither ownership nor eligibility/priority joint distributions are observed in CPS.']))
