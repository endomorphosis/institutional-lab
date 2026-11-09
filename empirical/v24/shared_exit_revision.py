"""CPS-linked shared-capacity fixtures under stipulated noisy policy revision."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.shared_exit_revision import revision_model,simulate_revision
from institutional_lab.empirical_exit_game import _hash
from .shared_exit_game import assessment as game_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def assessment(path):
    upstream=game_assessment(path);cases={}
    for name,game in upstream['scenarios'].items():
        inputs=game['inputs'];residents=[dict(row,owner_pv=F(row['owner_pv'])) for row in inputs['residents']]
        model=revision_model(residents,capacity=inputs['capacity'],extraction_gains=tuple(map(F,inputs['extraction_gains'])))
        if model['game_sha256']!=_hash(game):raise ValueError('upstream game reconstruction mismatch')
        cases[name]=dict(model=model,simulations=[simulate_revision(model,initial_profile=start,updates=10000,seed=seed) for start,seed in (('HH',17),('DD',29))])
    return dict(schema='institutional-lab/labor-shared-exit-revision/v1',cases=cases,
        upstream_game_assessment_sha256=_hash(upstream),labor_value_calculation=upstream['labor_value_calculation'],
        exact_labor_fit=upstream['exact_labor_fit'],resident_labor_states=upstream['resident_labor_states'],
        whole_society_validated=False,calendar_time_calibrated=False,
        assumptions=['Same two synthetic U/E residents, gains 40, fixed affordability/nested demand/global priority as shared-game report. SHED not used.',
            'Every update reevaluates counterfactual policy payoffs for the same fixed resident fixture. No actual cumulative departure/removal or cash-flow ledger.',
            'Epsilon 1/10 is illustrative exploration, not fitted behavior. Uniform owner revision and tie-breaking are assumptions.',
            'Owner expected PV is not resident welfare. No second discount or conversion between labor months and policy updates.'],
        limitations=['Asymmetric two-owner dynamics retained; not a symmetric Moran approximation or empirical institutional law.',
            'Seeded paths are conditional stochastic diagnostics with temporal dependence, not empirical confidence intervals or guaranteed convergence demonstrations.'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        proof=verify_sources();path=ROOT/'sources/monthly.csv';result=assessment(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=proof,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:v['model']['stationary'] for k,v in result['cases'].items()}))

if __name__=='__main__':main()
