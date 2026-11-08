"""Conditional endpoint stress environments in exact institutional strategy revision."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_exit_capacity import load_capacity_profile
from institutional_lab.empirical_exit_game import _hash
from institutional_lab.empirical_institutional_revision import DirectPVGame, revision_assessment
from .finite_support_bridge import assessment as support_assessment
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from empirical.v23.ingest import verify as verify_capacity


def assessment(labor_path, profile):
    upstream = support_assessment(labor_path, profile)
    cases = {}
    for method, environments in upstream['cases'].items():
        cases[method] = {}
        for environment, case in environments.items():
            support = case['finite_support']
            mass = F(support['inputs']['adult_equivalent_mass'])
            gain = F(support['inputs']['extraction_gain_pv'])/mass
            endpoints = {}
            for index, endpoint in enumerate(('lower','upper')):
                loss = F(support['net_owner_loss_pv'][index])/mass
                endpoints[endpoint] = dict(
                    revision=revision_assessment(DirectPVGame(loss,g=gain)),
                    loss_per_adult_equivalent=str(loss),
                    attainable_divisible_mass_witness_sha256=_hash(support['witnesses'][endpoint]))
            cases[method][environment] = dict(endpoints=endpoints,
                cohort_mass=str(mass), finite_support_assay_sha256=_hash(support),
                labor_value_calculation=case['labor_value_calculation'],
                source_profile_sha256=_hash(profile),
                transport_assumptions=case['transport_assumptions'])
    return dict(schema='institutional-lab/empirical-institutional-revision/v1',cases=cases,
        upstream_assessment_sha256=_hash(upstream), exact_labor_fit=upstream['exact_labor_fit'],
        assumptions=[
            'Signed aggregate owner loss and extraction gain divided by the SAME declared cohort mass; no currency conversion or second discount.',
            'Exit penalty applies only extract-versus-honor encounter; this outside-option proxy is stipulated, not source-identified.',
            'Fixed L=10,B=1,S=0,fitness offset=20,N=4,mutation=1/100 across every case; no case-specific offset or parameter selection.',
            'One fixed conditional payoff environment is repeated indefinitely under pairwise no-self encounters and Moran strategy replacement.',
            'Constant-N strategies are institutional revision units, not departing residents or labor states; N is not the adult-equivalent cohort mass.'],
        limitations=[
            'Endpoint stress outcomes only: not bounds on stationary uncertainty, empirical institution rankings, ESS claims or causal effects.',
            'Each loss endpoint is attainable only under the divisible-mass joint/priority assumptions; different endpoints can require different unobserved associations.',
            'Stationarity is an exact consequence of stipulated positive affine fitness and mutation, not a measured long-run society prediction.',
            'CPS/SHED transport and fiscal rewards remain explicit scenario assumptions; no common-population or observed owner-return identification.'],whole_society_validated=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents: parser.error('output must be outside empirical input tree')
    if output.exists(): parser.error('refusing to overwrite an existing report')
    try:
        labor=verify_sources();capacity=verify_capacity();path=ROOT/'sources/monthly.csv'
        result=assessment(path,load_capacity_profile())
    except (ValueError,OSError) as error: parser.error(str(error))
    result['source_verification']=dict(labor=labor,capacity=capacity,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream: stream.write(json.dumps(result,indent=2,allow_nan=False)+'\n')
    print('Saved all twelve conditional endpoint stress cases.')


if __name__=='__main__':main()
