"""Aggregate state-change non-identification from retained stock margins."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.turnover_identification import identify_turnover
from institutional_lab.empirical_exit_game import _hash
from .stock_flow_identification import evaluate as cell_evaluate
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def evaluate(path):
    source=cell_evaluate(path)
    return dict(schema='institutional-lab/turnover-development-identification/v1',underlying_cell_report_hash=_hash(source),
        endpoints=[dict(origin_month=r['origin_month'],target_month=r['target_month'],
            identification=identify_turnover(tuple(map(F,r['identification']['origin_shares'])),tuple(map(F,r['identification']['destination_shares'])))) for r in source['endpoints']],
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['Hypothetical closed-population couplings of separately normalized stock margins; actual CPS universe is open and changing.',
            'State changes between endpoints omit within-month transitions and returns. This is not job turnover, employer switching, migration or institutional exit.',
            'Stock margins alone do not identify aggregate labor-state changes. Retained empirical gross flows supply additional information not used in these bounds.',
            'Inspected revised-vintage development data, no new forecast or calibration claim; exact mathematical feasibility is not empirical regime evidence or a Lean-checked theorem.'])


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
