"""Observed core-flow accounting versus hypothetical stock-only feasibility."""
import argparse
import csv
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
from institutional_lab.empirical_exit_game import _hash, _jsonable
from institutional_lab.turnover_identification import identify_turnover
from .turnover_identification import evaluate as stock_evaluate
from empirical.v22.evaluate import ROOT, CORE, load_rows
from empirical.v22.fetch_sources import verify_sources


def core_accounting(values):
    if type(values) not in (list,tuple) or len(values)!=9:raise ValueError('nine exact nonnegative core masses required')
    for v in values:
        if type(v) not in (int,F) or v<0 or F(v).numerator.bit_length()>128 or F(v).denominator.bit_length()>128:
            raise ValueError('bounded exact nonnegative core masses required')
    total=sum(values,F(0))
    if total<=0:raise ValueError('positive core mass required')
    joint=tuple(tuple(F(values[3*i+j])/total for j in range(3)) for i in range(3))
    p=tuple(sum(row) for row in joint);q=tuple(sum(row[j] for row in joint) for j in range(3))
    bounds=identify_turnover(p,q);changed=sum(joint[i][j] for i in range(3) for j in range(3) if i!=j)
    if not F(bounds['state_change_lower'])<=changed<=F(bounds['state_change_upper']):raise ValueError('observed joint outside own-margin bounds')
    return _jsonable(dict(core_mass_thousands=total,observed_core_joint=joint,core_origin_shares=p,core_destination_shares=q,
        observed_core_state_change_share=changed,core_margin_bounds=bounds,
        distance_above_core_lower=changed-F(bounds['state_change_lower']),distance_below_core_upper=F(bounds['state_change_upper'])-changed))


def evaluate(path):
    load_rows(path)
    with Path(path).open(newline='') as stream:rows={r['month']:r for r in csv.DictReader(stream)}
    stock=stock_evaluate(path);endpoints=[]
    for record in stock['endpoints']:
        row=rows[record['target_month']]
        for key in CORE:
            if re.fullmatch(r'[0-9]{1,10}(?:\.[0-9]{1,6})?',row[key]) is None:raise ValueError('bounded plain decimal core masses required')
        account=core_accounting(tuple(F(row[k]) for k in CORE));previous=record['identification']
        p=tuple(map(F,account['core_origin_shares']));q=tuple(map(F,account['core_destination_shares']))
        stock_p=tuple(map(F,previous['origin_shares']));stock_q=tuple(map(F,previous['destination_shares']))
        endpoints.append(dict(origin_month=record['origin_month'],target_month=record['target_month'],core=account,
            stock_only_bounds=dict(lower=previous['state_change_lower'],upper=previous['state_change_upper']),
            origin_core_vs_stock_tv=sum(abs(a-b) for a,b in zip(p,stock_p))/2,
            destination_core_vs_stock_tv=sum(abs(a-b) for a,b in zip(q,stock_q))/2,
            stock_margin_comparison_valid=(p==stock_p and q==stock_q)))
    return _jsonable(dict(schema='institutional-lab/observed-core-turnover/v1',underlying_stock_report_hash=_hash(stock),endpoints=endpoints,
        evidence_role='descriptive_accounting_of_retained_rounded_survey_core_flows_not_forecast',
        held_out_validation_established=False,whole_society_validated=False,
        limitations=['Observed core joint is each target-month nine-cell E/U/N flow table normalized by its own total; external-universe flows are excluded.',
            'Core-origin and destination margins generally differ from separately normalized stock margins. Only own-core-margin bounds are used to check observed-flow feasibility.',
            'Stock-only bounds are shown for context, not scored against observed core turnover when margins differ. The comparison-valid flag tests exact mathematical margin equality, not survey validity.',
            'Persistence is a stock forecast benchmark: its predictive success does not imply zero individual transitions. This report does not reject persistence as a stock forecast.',
            'Rounded adjusted survey estimates are empirical inputs, not exact population probabilities; hash integrity is not external authentication or measurement certainty.',
            'Endpoint E/U/N label changes are not employer/job turnover, within-month moves, migration or institutional exits. No causal institutional effect or society validation.']))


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
