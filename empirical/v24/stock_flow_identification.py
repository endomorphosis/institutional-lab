"""Stock-margin non-identification illustration on retained development data."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.stock_flow_identification import identify_stock_flows
from institutional_lab.empirical_exit_game import _hash
from .rolling_share_forecast import evaluate as rolling_evaluate
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def evaluate(path):
    source=rolling_evaluate(path);origins={r['origin_month']:r for r in source['origins']}
    records=[]
    for row in source['by_horizon']['1']['endpoints']:
        initial=origins[row['origin_month']]['initial_shares']
        records.append(dict(origin_month=row['origin_month'],target_month=row['target_month'],
            identification=identify_stock_flows(tuple(map(F,initial)),tuple(map(F,row['observed_shares'])))))
    return dict(schema='institutional-lab/stock-flow-development-identification/v1',underlying_forecast_report_hash=_hash(source),endpoints=records,
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['These are hypothetical closed-population couplings of separately normalized stock margins, not identified CPS gross flows.',
            'Actual source populations have external-universe entry/exit, changing totals and survey/adjustment discrepancies. Normalization does not remove those mechanisms.',
            'Retained CPS core gross flows provide additional empirical information beyond stocks; this diagnostic neither replaces nor estimates them.',
            'Previously inspected revised-vintage stock margins. Bounds are mathematical conditional feasibility, not statistical uncertainty intervals, empirical evidence for an institutional regime or Lean-checked proofs.'])


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args();output=args.output.resolve();empirical=ROOT.parent.resolve()
    if output==empirical or empirical in output.parents:parser.error('output must be outside empirical input tree')
    if output.exists():parser.error('refusing to overwrite an existing report')
    try:
        proof=verify_sources();path=ROOT/'sources/monthly.csv';result=evaluate(path)
    except (ValueError,OSError) as error:parser.error(str(error))
    result['source_verification']=dict(labor=proof,external_source_authentication=False)
    result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('x') as stream:stream.write(json.dumps(result,indent=1,allow_nan=False)+'\n')

if __name__=='__main__':main()
