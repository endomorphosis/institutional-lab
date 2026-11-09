"""Synthetic CPS-linked myopic policy revision with actual persistent exits."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.coupled_exit_revision import simulate_coupled
from institutional_lab.empirical_exit_game import _hash
from .shared_exit_game import assessment as game_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=game_assessment(path);fixture=upstream['scenarios']['one_shared_slot']['inputs']['residents']
    residents=[dict(r,owner_pv=F(r['owner_pv'])) for r in fixture]
    return dict(schema='institutional-lab/labor-coupled-exit-revision/v1',
        cases={str(capacity):{str(seed):simulate_coupled(residents,destination_capacity=capacity,gains_per_resident=(40,40),initial_profile='HH',epsilon=F(1,10),ticks=10,seed=seed) for seed in (17,29)} for capacity in (1,2)},
        upstream_game_assessment_sha256=_hash(upstream),labor_value_calculation=upstream['labor_value_calculation'],exact_labor_fit=upstream['exact_labor_fit'],
        resident_labor_states=upstream['resident_labor_states'],
        assumptions=['CPS mechanism transported to two synthetic U/E residents; ownership/demand/affordability/priority/net receipts remain stipulated. SHED not used.',
            'Gain 40 is now PER CURRENT RESIDENT, not a fixed gain after residents leave. Noise 1/10 and update cadence are unestimated.',
            'Destination occupancy persists, no arrivals/releases/replacements. PV labels remain fixed decision-date expected values, not realized receipts or destination benefit.'],
        whole_society_validated=False,calendar_time_calibrated=False)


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
    print(json.dumps({c:{s:r['final_destination_ids'] for s,r in v.items()} for c,v in result['cases'].items()}))

if __name__=='__main__':main()
