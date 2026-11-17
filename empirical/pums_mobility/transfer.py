"""Retrospective DC PUMS transfer; target-only replication with predictions fixed."""
import argparse
import copy
import csv
from decimal import Decimal, localcontext
import math
from fractions import Fraction as F
import io
import json
from pathlib import Path
from . import pilot, age_profile
from ..residential_mobility.ingest import AGES

PRIOR=pilot.ROOT/'prior_2023'
ZIP_URL='https://www2.census.gov/programs-surveys/acs/data/pums/2023/1-Year/csv_pdc.zip'
VERIFY_URL='https://www2.census.gov/programs-surveys/acs/tech_docs/pums/estimates/pums_estimates_23.csv'

def extract_archive(raw):
    # These shared extractors validate a year-invariant column/mobility mapping.
    # Replace only their output identity; never relabel a stored 2024 observation.
    pooled=pilot.extract_archive(raw)
    ages=age_profile.extract_archive(raw)
    for data,kind in ((pooled,'pooled'),(ages,'age')):
        data['year']=2023
        data['schema']='institutional-lab/pums-dc-2023-'+kind+'/v1'
    return pooled,ages

def validate_prior(pooled,ages):
    for data,kind in ((pooled,'pooled'),(ages,'age')):
        if (data['schema']!='institutional-lab/pums-dc-2023-'+kind+'/v1'
                or type(data['year']) is not int or data['year']!=2023 or data['state']!='11'):
            raise ValueError('Prior identity mismatch')
    # Structural validator adapter only; copies keep original provenance intact.
    p,a=copy.deepcopy(pooled),copy.deepcopy(ages)
    p.update(year=2024,schema='institutional-lab/pums-dc-aggregates/v1')
    a.update(year=2024,schema='institutional-lab/pums-dc-age-aggregates/v1')
    return age_profile.validate_aggregates(a,p)

def load_prior(root=PRIOR,source_zip=None):
    root=Path(root)
    manifest=json.loads((root/'manifest.json').read_text())
    if (manifest['schema']!='institutional-lab/pums-dc-transfer-prior/v1'
            or manifest['year']!=2023 or manifest['state']!='11'
            or manifest['sources']['csv_pdc_2023.zip']['url']!=ZIP_URL
            or manifest['sources']['verification_dc.csv']['url']!=VERIFY_URL):
        raise ValueError('Prior manifest identity mismatch')
    data={name:json.loads(pilot.verified((root/name).read_bytes(),manifest['normalized'][name]))
          for name in ('aggregates.json','age_aggregates.json')}
    pooled,ages=data['aggregates.json'],data['age_aggregates.json']
    groups=validate_prior(pooled,ages)
    if source_zip is not None:
        raw=pilot.verified(Path(source_zip).read_bytes(),manifest['sources']['csv_pdc_2023.zip'])
        if extract_archive(raw)!=(pooled,ages): raise ValueError('Prior source reproduction mismatch')
    raw=pilot.verified((root/'verification_dc.csv').read_bytes(),manifest['sources']['verification_dc.csv'])
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    checks={}
    for group,label in pilot.VERIFY.items():
        matches=[r for r in rows if r['STATE']=='11' and r['CHARACTERISTIC']==label]
        if len(matches)!=1: raise ValueError('Require unique prior verification row')
        row=matches[0]
        stats=pilot.sdr(pooled['groups'][group]['weighted_sums'],allow_zero=(group=='all_persons'))
        official=[int(row['PUMS_'+key+'_23']) for key in ('EST','SE','MOE')]
        if (stats['estimate']!=official[0] or abs(stats['standard_error']-official[1])>.5
                or abs(stats['moe_90']-official[2])>.5):
            raise ValueError('Prior official verification mismatch')
        checks[group]={'computed':stats,'published_estimate':official[0],
                       'published_se':official[1],'published_moe_90':official[2]}
    return groups,checks,manifest

def fit(groups):
    local={a:F(groups[a]['numerator'][0],groups[a]['denominator'][0]) for a in AGES}
    pooled=F(sum(groups[a]['numerator'][0] for a in AGES),
             sum(groups[a]['denominator'][0] for a in AGES))
    return {'prior_age':local,'prior_pooled':{a:pooled for a in AGES}}

def brier(prediction,outcome):
    """Expected two-category Brier score, not the scalar one-category convention."""
    return 2*(prediction**2-2*prediction*outcome+outcome)

def target_sdr(values):
    variance=F(4,80)*sum((x-values[0])**2 for x in values[1:])
    if variance<=0: raise ValueError('Degenerate target score variance')
    with localcontext() as ctx:
        ctx.prec=50
        decimal=str(Decimal(variance.numerator)/Decimal(variance.denominator))
    se=math.sqrt(float(variance))
    return {'estimate':float(values[0]),'variance_decimal_50':decimal,
            'standard_error':se,'moe_90':1.645*se}

def score(models,groups):
    vectors={label:{m:[] for m in models} for label in ('target_population','equal_age')}
    by_age={}
    for k in range(81):
        masses={a:groups[a]['denominator'][k] for a in AGES}
        if any(n<=0 for n in masses.values()): raise ValueError('Nonpositive target denominator')
        total=sum(masses.values())
        q={a:F(groups[a]['numerator'][k],masses[a]) for a in AGES}
        losses={m:{a:brier(p[a],q[a]) for a in AGES} for m,p in models.items()}
        if k==0:
            by_age={a:{'target_changed_share':float(q[a]),
                       'scores':{m:float(losses[m][a]) for m in models}} for a in AGES}
        for label,weights in (('target_population',{a:F(masses[a],total) for a in AGES}),
                              ('equal_age',{a:F(1,len(AGES)) for a in AGES})):
            for m in models:
                vectors[label][m].append(sum(weights[a]*losses[m][a] for a in AGES))
    result={}
    for label,methods in vectors.items():
        difference=[a-b for a,b in zip(methods['prior_age'],methods['prior_pooled'])]
        result[label]={'full_scores':{m:float(v[0]) for m,v in methods.items()},
                       'age_minus_pooled':target_sdr(difference),
                       'full_and_replicate_differences':[str(x) for x in difference]}
    return {'by_age':by_age,'summaries':result}

def evaluate(prior_root=PRIOR,target_root=pilot.ROOT,source_zip=None):
    prior,checks,manifest=load_prior(prior_root,source_zip)
    models=fit(prior)  # No target read before both predictions are fixed.
    target_report=age_profile.evaluate(target_root)
    target_root=Path(target_root)
    target_manifest=json.loads((target_root/'age_manifest.json').read_text())
    raw=pilot.verified((target_root/'age_aggregates.json').read_bytes(),target_manifest['normalized']['age_aggregates.json'])
    target=json.loads(raw)['groups']
    return {'schema':'institutional-lab/pums-dc-transfer/v1','fit_year':2023,'target_year':2024,
            'predictions':{m:{a:str(p) for a,p in values.items()} for m,values in models.items()},
            'prior_verification':checks,'evaluation':score(models,target),
            'prior_source_sha256':{k:v['sha256'] for k,v in manifest['sources'].items()},
            'prior_aggregate_sha256':{k:v['sha256'] for k,v in manifest['normalized'].items()},
            'target_archive_sha256':target_report['source_archive_sha256'],
            'target_aggregate_sha256':target_report['age_aggregate_sha256'],
            'scope':'Retrospective DC PUMS transfer after 2024 inspection. Predictions use only 2023 '
                    'full estimates. Target-only SDR recomputes 2024 rates and composition weights. '
                    'Predictions remain fixed; training uncertainty and cross-year covariance are NOT '
                    'included or assumed zero. Replicate indices are never paired across years. '
                    'This is target-estimator sampling variability for a fixed scoring rule, not total '
                    'forecast uncertainty, untouched validation, B07001 covariance or causal evidence. '
                    'Individual normal-approximation MOEs are not simultaneous coverage or all-error bounds.'}

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-zip',type=Path)
    args=parser.parse_args()
    print(json.dumps(evaluate(source_zip=args.source_zip),indent=2))
