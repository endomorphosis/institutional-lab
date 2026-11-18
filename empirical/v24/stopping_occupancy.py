"""Occupancy-weighted attribution of previously defined stopping-policy regret."""
import hashlib
import json
from fractions import Fraction as F
from .stopping_exit import evaluate as stopping,RADII,GAINS,HORIZON
from .rolling_share_forecast import METHODS
from .transition_brier_diagnostic import evaluate as transitions
from .exit_decision_diagnostic import REWARDS,DISCOUNT
from empirical.v22.evaluate import ROOT
from empirical.v22.fetch_sources import verify_sources
from institutional_lab.empirical_exit_game import _hash,_jsonable
from institutional_lab.stopping_occupancy import audit


def _sum(values):
    return sum(values,F(0))


def evaluate(path):
    source=stopping(path);targets=transitions(path)['endpoints']
    by_origin={t['origin_month']:i for i,t in enumerate(targets)};buckets={};audit_hashes=[]
    for case in source['cases']:
        index=by_origin[case['origin_month']]
        actual=tuple(tuple(tuple(map(F,row)) for row in target['observed_transition_rows'])
                     for target in targets[index:index+HORIZON])
        for record in case['records']:
            for weighting in ('equal_state','origin_stock'):
                initial=(F(1,3),)*3 if weighting=='equal_state' else tuple(map(F,case['origin_stock_weights']))
                result=audit(actual,REWARDS,record['gain'],record['policy_by_remaining'],initial,discount=DISCOUNT)
                expected=_sum(p*F(v) for p,v in zip(initial,record['values']))
                if result['value']!=expected:raise ArithmeticError('Prior policy evaluation mismatch')
                key=(weighting,record['method'],F(record['radius']))
                buckets.setdefault(key,[]).append((record['gain'],result))
                audit_hashes.append(_hash(dict(origin=case['origin_month'],method=record['method'],radius=record['radius'],
                                              gain=record['gain'],weighting=weighting,audit=result)))
    summaries=[]
    for weighting in ('equal_state','origin_stock'):
        for method in METHODS:
            for radius in RADII:
                records=buckets[(weighting,method,radius)];results=[r for _,r in records];n=len(results)
                def mean(field):return _sum(r[field] for r in results)/n
                opening=[_sum(_sum(r['layers'][t]['opening_mass']) for r in results)/n for t in range(HORIZON)]
                disagreed=[_sum(r['layers'][t]['disagreeing_mass'] for r in results)/n for t in range(HORIZON)]
                positive=[_sum(r['layers'][t]['positive_gap_mass'] for r in results)/n for t in range(HORIZON)]
                contributions=[[_sum(r['layers'][t]['discounted_regret_contributions'][s] for r in results)/n for s in range(3)] for t in range(HORIZON)]
                summaries.append(dict(weighting=weighting,method=method,radius=radius,
                    mean_value=mean('value'),mean_regret=mean('regret'),
                    mean_discounted_receipts=mean('discounted_receipts'),mean_discounted_extraction=mean('discounted_extraction'),
                    mean_terminal_unextracted_mass=mean('terminal_unextracted_mass'),
                    opening_mass_by_time=opening,disagreeing_mass_by_time=disagreed,positive_gap_mass_by_time=positive,
                    disagreement_fraction_of_visits=_sum(disagreed)/_sum(opening),
                    positive_gap_fraction_of_visits=_sum(positive)/_sum(opening),
                    regret_contributions_by_time_state=contributions,
                    extraction_mass_by_time=[_sum(_sum(r['layers'][t]['extracted_mass']) for r in results)/n for t in range(HORIZON)],
                    by_gain=[dict(gain=g,mean_regret=_sum(r['regret'] for gain,r in records if gain==g)/len(source['cases']),
                        mean_terminal_unextracted_mass=_sum(r['terminal_unextracted_mass'] for gain,r in records if gain==g)/len(source['cases']))
                        for g in GAINS]))
    return _jsonable(dict(schema='institutional-lab/stopping-occupancy/v1',source_stopping_report_sha256=_hash(source),
        preterminal_wait_margins=[dict(gain=g,lower_margin=DISCOUNT*(min(REWARDS)+g)-g) for g in GAINS],
        audit_count=len(audit_hashes),ordered_audit_hashes_sha256=_hash(audit_hashes),horizon=HORIZON,
        summaries=summaries,
        scope='Exact forward mass flow under each frozen policy and observed monthly Markov matrices, not person tracking. '
              'Discounted policy-occupancy times hindsight one-step advantage sums to total hindsight regret. '
              'Opening mass, extraction probability and disagreement exposure are not sample counts. '
              'Inherited exploratory gain grid and hindsight information benchmark; no policy selection, confidence interval or institutional causal claim.'))


def retained():
    proof=verify_sources();path=ROOT/'sources/monthly.csv';result=evaluate(path)
    result['source_verification']=proof;result['labor_csv_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    return result


if __name__=='__main__':print(json.dumps(retained(),indent=2))
