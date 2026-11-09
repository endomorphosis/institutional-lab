"""Exact probabilities for the CPS-linked synthetic coupled relocation scenario."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.coupled_exit_distribution import exact_distribution
from institutional_lab.empirical_exit_game import _hash
from .shared_exit_game import assessment as game_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=game_assessment(path);fixture=upstream['scenarios']['one_shared_slot']['inputs']['residents']
    residents=[dict(r,owner_pv=F(r['owner_pv'])) for r in fixture]
    return dict(schema='institutional-lab/labor-coupled-exit-distribution/v1',
        cases={str(capacity):{str(h):exact_distribution(residents,destination_capacity=capacity,gains_per_resident=(40,40),ticks=h) for h in (10,20)} for capacity in (1,2)},
        upstream_game_assessment_sha256=_hash(upstream),exact_labor_fit=upstream['exact_labor_fit'],labor_value_calculation=upstream['labor_value_calculation'],
        assumptions=['Same synthetic U/E joint fixture and per-current-resident gain 40, initial HH, epsilon 1/10 as coupled simulator. SHED not used.',
            'All branches enumerated and merged exactly, no sampled seeds or empirical confidence intervals.'],whole_society_validated=False,calendar_time_calibrated=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        proof=verify_sources();path=ROOT/'sources/monthly.csv';result=assessment(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=proof,external_source_authentication=False);result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=1,allow_nan=False)+'\n')
    print(json.dumps({c:{h:{k:float(F(p)) for k,p in r['destination_occupancy_distribution'].items()} for h,r in v.items()} for c,v in result['cases'].items()}))

if __name__=='__main__':main()
