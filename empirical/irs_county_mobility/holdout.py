"""Score the reserved IRS county wave with the already published frozen metric."""
from pathlib import Path
import argparse
import hashlib
import json

from empirical.irs_county_mobility.benchmark import DESIGN, extract, metric

FROZEN_COMMIT='0e188ca229c1e73c77599b35220c2f635a96c4e4'
SOURCE={
    'outflow': {
        'url':'https://www.irs.gov/pub/irs-soi/countyoutflow2324.csv',
        'sha256':'1c9b2addef8c29b1b475dfdba8c7311448c9d52ffba73e4954f8c06f1b0b909e',
    },
    'inflow': {
        'url':'https://www.irs.gov/pub/irs-soi/countyinflow2324.csv',
        'sha256':'6b92738f43c96fe8c773486d0afb4dcb744e3e78456d499fc7bc7dea17c10b1b',
    },
}


def score(outflow, inflow):
    data=DESIGN.with_name('development.json').read_bytes()
    reference=json.loads(data)['counties']
    observed=extract(outflow,inflow,expected={k:v['sha256'] for k,v in SOURCE.items()})
    return dict(schema='institutional-lab/irs-county-endpoints-holdout/v1',
                development_commit=FROZEN_COMMIT, development_sha256=hashlib.sha256(data).hexdigest(),
                source_2023_2024=SOURCE, observed=observed,
                errors=metric(reference,observed['counties']))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('outflow',type=Path)
    ap.add_argument('inflow',type=Path)
    a=ap.parse_args()
    print(json.dumps(score(a.outflow,a.inflow),indent=2,sort_keys=True))
