"""Apply the frozen IRS scoring arithmetic to explicitly declared model units."""
from pathlib import Path
import argparse
import json

from empirical.irs_county_mobility.benchmark import DESIGN, metric
from institutional_lab.open_endpoint_observer import observe


def score_shadow(payload, official):
    if payload.get('unit_kind')!='simulated_filing_unit':
        raise ValueError('Person/household counts are not IRS matched-return units')
    if payload.get('window')!='one_year':
        raise ValueError('Explicit one-year endpoint window required')
    observed=observe(official, payload['start'], payload['finish'], unit_kind=payload['unit_kind'])
    if any(c['origin_total']<=0 or c['destination_total']<=0 for c in observed['counties'].values()):
        raise ValueError('No positive matched denominator in at least one panel direction')
    return dict(
        status='model endpoint comparison, conditional on declared filing-unit crosswalk',
        model=observed, comparison=metric(official,observed['counties']))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('model_endpoints',type=Path)
    args=p.parse_args()
    reference=json.loads(DESIGN.with_name('holdout.json').read_text())['observed']['counties']
    print(json.dumps(score_shadow(json.loads(args.model_endpoints.read_text()),reference),
                     indent=2,sort_keys=True))
