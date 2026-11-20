"""Exact balanced synthetic design for the Swedish annual-outflow estimand."""
from dataclasses import asdict, dataclass
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

from .wealth_tax_target import POINT, TARGET, exact

ROOT = Path(__file__).resolve().parents[2]
TARGET_RECEIPT = '0027d0991134a1feae68ea21cf1e0826ef633c819e643258824735884ca35d2a'
REFORM_YEAR = 2007


@dataclass(frozen=True)
class PathBin:
    """Disjoint synthetic person count and three recorded abroad indicators."""
    people: int
    start_abroad: bool
    interior_abroad: bool
    end_abroad: bool


@dataclass(frozen=True)
class Cell:
    treated: bool
    year: int
    log_net_of_tax: F
    bins: tuple[PathBin, ...]


def count(cell):
    if not isinstance(cell,Cell) or type(cell.treated) is not bool or type(cell.year) is not int:
        raise ValueError('expected Boolean group and integer calendar year')
    if type(cell.log_net_of_tax) not in (int,F) or cell.log_net_of_tax>0:
        raise ValueError('exact nonpositive log net-of-tax value required')
    risk=out=outside=interior=returns=0
    for b in cell.bins:
        if (not isinstance(b,PathBin) or type(b.people) is not int or b.people<0
            or any(type(x) is not bool for x in (b.start_abroad,b.interior_abroad,b.end_abroad))):
            raise ValueError('invalid disjoint trajectory bin')
        if b.start_abroad:
            outside+=b.people
            continue
        risk+=b.people
        out+=b.people*b.end_abroad
        interior+=b.people*b.interior_abroad
        returns+=b.people*(b.interior_abroad and not b.end_abroad)
    if not risk:
        raise ValueError('empty start-resident denominator')
    return dict(at_risk=risk, gross_out=out, overseas_starts=outside,
                interior_abroad_among_starts=interior, observed_same_year_returns=returns)


def fit(cells, *, outcome, policy_variable):
    if outcome != TARGET.outcome or policy_variable != TARGET.policy_variable:
        raise ValueError('requires gross annual outflow and oriented log net-of-tax regressor')
    cells=list(cells)
    counts=[count(c) for c in cells]
    keys={(c.treated,c.year) for c in cells}
    years={c.year for c in cells}
    if (len(keys)!=len(cells) or keys!={(g,y) for g in (False,True) for y in years}
        or {y>=REFORM_YEAR for y in years}!={False,True}):
        raise ValueError('need one cell per group in every year, with pre and post years')
    post=[c.year>=REFORM_YEAR for c in cells]
    group=[c.treated for c in cells]
    weight=[F(1)]*len(cells)  # This toy gives equal weight to every group-year.
    z=[F(g and p) for g,p in zip(group,post)]
    x=[F(c.log_net_of_tax) for c in cells]
    y=[F(a['gross_out'],a['at_risk']) for a in counts]

    def residual(v):
        # Balance makes group and post orthogonal after centering their columns.
        avg=sum(v,F())/len(v)
        ga={g:sum((a for a,gg in zip(v,group) if gg==g),F())/group.count(g) for g in (False,True)}
        pa={p:sum((a for a,pp in zip(v,post) if pp==p),F())/post.count(p) for p in (False,True)}
        return [a-ga[g]-pa[p]+avg for a,g,p in zip(v,group,post)]

    rz,rx,ry=map(residual,(z,x,y))
    def dot(a,b):
        return sum((w*i*j for w,i,j in zip(weight,a,b)),F())
    zz,zx,zy=dot(rz,rz),dot(rz,rx),dot(rz,ry)
    if zx==0:
        raise ValueError('zero residualized first stage')
    return dict(
        cells=[dict(treated=c.treated,year=c.year,post=p,instrument=int(iv),
                    log_net_of_tax=exact(a),outflow=exact(b),**ct,
                    bins=[asdict(k) for k in c.bins],
                    residuals=dict(instrument=exact(dr),policy=exact(dx),outflow=exact(dy)))
               for c,p,iv,a,b,ct,dr,dx,dy in zip(cells,post,z,x,y,counts,rz,rx,ry)],
        cross_products=dict(instrument_squared=exact(zz),instrument_policy=exact(zx),instrument_outflow=exact(zy)),
        first_stage=exact(zx/zz),reduced_form=exact(zy/zz),coefficient=exact(zy/zx),
        weighting='equal group-year cells in this synthetic design',
        scope='synthetic identification arithmetic only; not study replication or institutional calibration')


def toy(return_counts=(0,200)):
    """Two pre and two post years, with different levels and a fixed toy slope."""
    rows=[]
    for g in (False,True):
        for year in (2005,2006,2007,2008):
            p=year>=REFORM_YEAR
            rate_count=(50 if g else 35) + (8 if p else 0) - (21 if g and p else 0)
            # Unrelated within-phase group-specific variation leaves reduced-form contrast unchanged.
            rate_count+=(1 if g else -1)*(-1 if year%2 else 1)
            x=F(-12 if g else -8,1000) + F(1 if p else 0,1000) + F(5 if g and p else 0,1000)
            r=return_counts[int(g)]
            rows.append(Cell(g,year,x,(
                PathBin(25000-rate_count-r,False,False,False),
                PathBin(rate_count,False,True,True),
                PathBin(r,False,True,False),
                PathBin(400,True,True,True),
                PathBin(20,True,True,False),
            )))
    return rows


def evaluate(root=ROOT):
    raw=(root/'validation/wealth_tax_exit_target/report.json').read_bytes()
    if sha256(raw).hexdigest()!=TARGET_RECEIPT:
        raise ValueError('pinned published target receipt changed')
    opts=dict(outcome=TARGET.outcome,policy_variable=TARGET.policy_variable)
    primary=fit(toy(),**opts)
    alternate=fit(toy((500,1000)),**opts)
    if primary['coefficient']!=exact(POINT) or alternate['coefficient']!=primary['coefficient']:
        raise AssertionError('constructed coefficient or endpoint invariance failed')
    return dict(target_receipt_sha256=TARGET_RECEIPT, study_point_for_arithmetic_only=exact(POINT),
                design=primary, alternate_interior_history=dict(
                    coefficient=alternate['coefficient'],
                    same_year_returns=[x['observed_same_year_returns'] for x in alternate['cells']],
                    interior_abroad=[x['interior_abroad_among_starts'] for x in alternate['cells']]),
                exclusions=['stock at year end','starts abroad','within-year travel and return with same domestic endpoints'],
                extrapolation='none', owner_incentive=None)


if __name__=='__main__':
    print(json.dumps(evaluate(),indent=2,sort_keys=True))
