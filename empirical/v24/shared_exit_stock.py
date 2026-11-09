"""CPS-linked synthetic residents actually relocate once into persistent slots."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.shared_exit_stock import simulate_stock
from institutional_lab.empirical_exit_game import _hash
from .shared_exit_game import assessment as game_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=game_assessment(path);fixture=upstream['scenarios']['one_shared_slot']['inputs']['residents']
    residents=[dict(r,owner_pv=F(r['owner_pv'])) for r in fixture]
    schedules={'simultaneous_D_then_repeat':['HH','DD','DD','HD','DD'],
               'owner1_moves_first':['HD','DD','DD','HD','DD']}
    cases={name:{str(capacity):simulate_stock(residents,destination_capacity=capacity,policies=policies) for capacity in (1,2)} for name,policies in schedules.items()}
    return dict(schema='institutional-lab/labor-shared-exit-stock/v1',cases=cases,
        upstream_game_assessment_sha256=_hash(upstream),labor_value_calculation=upstream['labor_value_calculation'],
        exact_labor_fit=upstream['exact_labor_fit'],resident_labor_states=upstream['resident_labor_states'],
        scope='Same verified CPS-derived synthetic U/E expected PV labels; ownership/affordability/demand/priority and schedules are stipulated. SHED not used.',
        units='Two indivisible synthetic residents and integer destination slots; fixed decision-date owner PV currency labels, not realized receipts.',
        limitations=['Ticks have no calibrated duration; labels do not decay and no new fiscal rewards accrue in this stock ledger.',
            'Unlike counterfactual revision, origin residents actually leave and cannot reapply. Extraction gains are not charged or paid in this ledger.',
            'Alternative schedules illustrate path dependence, not optimized strategies or observed institutional welfare.'],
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
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({s:{c:r['final_destination_ids'] for c,r in cases.items()} for s,cases in result['cases'].items()}))

if __name__=='__main__':main()
