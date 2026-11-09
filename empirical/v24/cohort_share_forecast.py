"""Already-inspected 2024 stock-share development evaluation from December2023."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
from institutional_lab.cohort_share_forecast import evaluate_share_forecasts
from .source_margin_cohort import source_cohorts
from .calibration_sensitivity import fit_window
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from institutional_lab.empirical_exit_game import _hash

TARGETS={1:'2024-01',3:'2024-03',6:'2024-06',12:'2024-12'}
PRIOR=Path(__file__).resolve().parents[2]/'validation/empirical_labor_fixed_origin/development.json'


def assessment(path):
    construction=source_cohorts(path);matrix,fit=fit_window(path,24);source=tuple(map(F,construction['exact_stock_shares']))
    with Path(path).open(newline='') as stream:rows={r['month']:r for r in csv.DictReader(stream)}
    observed={};target_rows={}
    for h,month in TARGETS.items():
        if month not in rows:raise ValueError('required endpoint stock month missing')
        row={key:rows[month][key] for key in ('month','E','U','N')};values=[]
        for s in 'EUN':
            if re.fullmatch(r'[0-9]{1,10}(?:\.[0-9]{1,6})?',row[s]) is None:raise ValueError('observed stocks require bounded plain decimals')
            values.append(F(row[s]))
        if sum(values)<=0:raise ValueError('positive observed stock total required')
        observed[h]=tuple(v/sum(values) for v in values);target_rows[str(h)]=row
    result=evaluate_share_forecasts(source,matrix,observed)
    return dict(schema='institutional-lab/cohort-share-forecast-assessment/v1',evaluation=result,exact_pre_origin_fit=fit,
        source_stock_row=construction['source_stock_row'],source_stock_row_sha256=construction['source_stock_row_sha256'],
        target_stock_rows=target_rows,target_stock_rows_sha256=_hash(target_rows),origin_month='2023-12',target_months={str(h):m for h,m in TARGETS.items()},
        prior_fixed_origin_report=dict(path='validation/empirical_labor_fixed_origin/development.json',sha256=hashlib.sha256(PRIOR.read_bytes()).hexdigest(),
            scope='Prior report measures stock-level errors over the forecast year. This report measures endpoint normalized stock shares, not interchangeable metrics.'),
        limitations=['Already-inspected revised-vintage 2024 development evaluation, not a new holdout or real-time prospective test.',
            'Closed-core composition excludes outside-universe entry/exit and changes in observed totals. Normalizing stock levels does not identify migration or repair omitted scope mechanisms.',
            'Dynamics discrepancy includes all model/observation/universe differences; it is not an identified causal transition error.',
            'Hamilton cohort composition rounding is deterministic, not empirical uncertainty. No choice of size, horizon or matrix based on these results.',
            'Exact arithmetic prevents numerical residual, not statistical or structural error. No institutional or whole-society validation.'],whole_society_validated=False)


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
    print(json.dumps({h:dict(source_tv=float(F(row['source_forecast_error']['total_variation'])),persistence_tv=float(F(row['persistence_error']['total_variation'])),rounding_tv={n:float(F(v['rounding_total_variation'])) for n,v in row['rounded_cohorts'].items()}) for h,row in result['evaluation']['endpoints'].items()}))

if __name__=='__main__':main()
