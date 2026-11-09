"""All calendar-phase nonoverlapping endpoint panels, not independent samples."""
import argparse
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
from institutional_lab.empirical_exit_game import _hash, _jsonable
from .labor_rate_metrics import evaluate as rate_evaluate, RATE_NAMES, ALL_METHODS
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources


def phase_panels(records, horizon):
    """Partition origins by absolute calendar month modulo a positive horizon."""
    if type(horizon) is not int or not 1 <= horizon <= 12:
        raise ValueError('horizon must be an integer in 1..12')
    bins = [[] for _ in range(horizon)]
    seen = set()
    for row in records:
        origin = row['origin_month']
        try:
            year, month = map(int, origin.split('-'))
        except (ValueError, AttributeError):
            raise ValueError('invalid origin month') from None
        if not 1 <= month <= 12 or not 1 <= year <= 9999 or origin != f'{year:04d}-{month:02d}':
            raise ValueError('invalid origin month')
        if origin in seen:
            raise ValueError('duplicate origin month')
        seen.add(origin)
        bins[(12 * year + month - 1) % horizon].append(row)
    panels = []
    for phase, rows in enumerate(bins):
        rows = sorted(rows, key=lambda r: r['origin_month'])
        comparisons = {}
        for rate in RATE_NAMES:
            comparisons[rate] = {}
            for model in ALL_METHODS:
                if model == 'persistence':
                    continue
                valid = [r for r in rows if all(v is not None for v in
                    (r['observed_rates'][rate], r['predicted_rates'][model][rate], r['predicted_rates']['persistence'][rate]))]
                differences = [abs(F(r['predicted_rates'][model][rate]) - F(r['observed_rates'][rate]))
                    - abs(F(r['predicted_rates']['persistence'][rate]) - F(r['observed_rates'][rate])) for r in valid]
                comparisons[rate][model] = dict(scored_origins=[r['origin_month'] for r in valid],
                    unscored_origins=[r['origin_month'] for r in rows if r not in valid],
                    mean_absolute_error_difference=sum(differences, F(0))/len(valid) if valid else None,
                    wins=sum(d < 0 for d in differences), ties=sum(d == 0 for d in differences), losses=sum(d > 0 for d in differences))
        panels.append(dict(calendar_phase=phase, origins=[r['origin_month'] for r in rows], comparisons=comparisons))
    return _jsonable(panels)


def evaluate(path):
    source = rate_evaluate(path)
    return dict(schema='institutional-lab/nonoverlap-rate-diagnostic/v1',
        underlying_rate_report_hash=_hash(source),
        by_horizon={h: phase_panels(group['endpoints'], int(h)) for h, group in source['by_horizon'].items()},
        difference_definition='model absolute rate error minus persistence absolute rate error; negative favors model',
        phase_definition='(12*year + month - 1) modulo horizon; retain every phase including empty panels',
        evaluation_role='exploratory_previously_inspected_development_not_holdout',
        held_out_validation_established=False, whole_society_validated=False,
        limitations=['Within a phase, (origin, target] forecast intervals do not overlap. Training data, boundary observations and macroeconomic shocks can still be shared; these are not independent samples.',
            'All phases and all three rates retained without favorable phase selection. Small panels are descriptive only: no confidence intervals, significance tests or effective sample size claims.',
            'Pairwise scores use the same observed/model/persistence-defined origins; missing unemployment rates are not imputed.',
            'No new forecasts or empirical observations: unchanged revised-vintage stock-derived rates, not independent headline-rate data or prospective validation.'])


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
