"""Exact incoming-stage transport comparison; aggregate results only."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

from .conditional_ratio import encoded
from .ingest import read_records
from .lag_pairs import summarize
from .panel_transport import key_for, score, select, target_records
from .propensity_counts import SOURCES, _decode
from .replicate_join import collapse

ROOT = Path(__file__).resolve().parents[2]
PANEL_DIGEST = '2658a4be4d5137ed958dd5a971a3e99da69a5f1c3a3afc1a0afb204c8efae7fc'
WEIGHTED_KEYS = ('domain_weight','count_weight_mass','month_weight_mass','joint_pair_sum',
                 'half_factorial_second','independent_pair_sum','global_multiplier')


def source_domains(records):
    """Keep primary-only complete histories, with one December weight per ID."""
    monthly = defaultdict(dict)
    def capture():
        for r in records:
            monthly[key_for(r)][r['MONTHCODE']] = r['TMOVER']
            yield r
    primary, excluded = collapse(capture())
    pooled, incoming = [], []
    for key, person in primary.items():
        if not person['complete']:
            continue
        row = ([int(monthly[key][str(m)]) >= 2 for m in range(2,13)], person['weight'])
        pooled.append(row)
        if (person['panel'],person['wave']) == (2023,1):
            incoming.append(row)
    return pooled,incoming,set(monthly),excluded


def audit_source(pooled, prior):
    summary = summarize(pooled)
    pair_keys = ('first_month','second_month','weighted_joint_pair_mass','weighted_pair_denominator')
    def pair_weights(r):
        return [tuple(c[k] for k in pair_keys) for c in r['pair_cells']]
    if (any(summary[k]!=prior[k] for k in WEIGHTED_KEYS)
        or pair_weights(summary)!=pair_weights(prior)):
        raise ValueError('source weighted-domain parity failed')
    delta=summary['domain_people']-prior['domain_people']
    zero=sum(w==0 for _,w in pooled)
    if not 0 <= delta <= zero:
        raise ValueError('source person-count discrepancy exceeds zero-weight records')
    return dict(primary_complete_people=len(pooled), frozen_matched_complete_people=prior['domain_people'],
                source_complete_person_count_difference=delta, source_primary_zero_weight_complete_people=zero,
                weighted_count_month_and_55_pair_parity=True)


def compare(pooled_multiplier, incoming_multiplier, target_rows, frozen_result):
    """Keep both multipliers independent of target joint/count outcomes."""
    pooled = score(target_rows,pooled_multiplier)
    if pooled!=frozen_result:
        raise ValueError('target frozen transport parity failed')
    if pooled['observed_multiplier'] is None:
        raise ValueError('target multiplier unidentified: no positive pair opportunities')
    incoming = score(target_rows,incoming_multiplier)
    independent = score(target_rows,1)
    target = _decode(pooled['observed_multiplier'])
    total=pooled_multiplier-target
    stage=pooled_multiplier-incoming_multiplier
    remaining=incoming_multiplier-target
    if stage+remaining!=total:
        raise AssertionError('multiplier decomposition failed')
    models={}
    for name,r in [('pooled_origin',pooled),('incoming_origin',incoming),('independence',independent)]:
        expected=r['counts']['transported']
        observed=r['counts']['observed']['moments']
        models[name]=dict(
            multiplier=r['frozen_multiplier'], predicted_pair_sum=r['expected_pair_sum'],
            count_prediction=expected,
            absolute_errors={k:encoded(abs(_decode(expected['moments'][k])-_decode(observed[k])))
                             for k in ('any','repeat')},
            lag_observed_minus_predicted=[dict(lag=c['lag'],raw_support=c['raw_joint_pair_occurrences'],
                                              residual=c['observed_minus_transported']) for c in r['lags']],
            adjacent_residual=r['adjacent']['observed_minus_transported'],
            nonadjacent_residual=r['nonadjacent']['observed_minus_transported'])
        models[name]['absolute_errors']['pooled_pairs']=encoded(abs(_decode(r['observed_minus_transported_pair_sum'])))
    return dict(decomposition=dict(pooled_minus_target=encoded(total),pooled_minus_incoming=encoded(stage),
                                  incoming_minus_target=encoded(remaining),
                                  stage_term_over_total=encoded(stage/total) if total else None),
                observed_multiplier=encoded(target), observed_pair_sum=pooled['observed_pair_sum'],
                observed_count_distribution=pooled['counts']['observed'], models=models,
                target_month_rates=pooled['target_month_rates'],design_based_p_value=None)


def frozen(root,name,digest):
    raw=(root/'validation'/name/'report.json').read_bytes()
    if sha256(raw).hexdigest()!=digest:
        raise ValueError('frozen receipt changed: '+name)
    return json.loads(raw)


def evaluate(old_dir,new_dir,root=ROOT):
    lag_digest=SOURCES['sipp_lag_pairs']
    lag=frozen(root,'sipp_lag_pairs',lag_digest)['result']
    target=frozen(root,'sipp_panel_transport',PANEL_DIGEST)
    if target['training_receipt_sha256']!=lag_digest or (target['target_panel'],target['target_wave'])!=(2024,1):
        raise ValueError('target source definition mismatch')
    pooled,incoming,keys,excluded=source_domains(read_records(old_dir,extra_fields=('WPFINWGT',)))
    parity=audit_source(pooled,lag)
    rows,target_audit=select(target_records(new_dir),keys)
    if target_audit!=target['source_audit']:
        raise ValueError('target overlap/domain audit parity failed')
    stage=summarize(incoming)
    if stage['global_multiplier'] is None:
        raise ValueError('source incoming multiplier unidentified')
    result=compare(_decode(lag['global_multiplier']),_decode(stage['global_multiplier']),rows,target['result'])
    return dict(source_receipt_sha256=lag_digest,target_receipt_sha256=PANEL_DIGEST,
                source_reference_year=2022, source_incoming_panel=2023, source_incoming_wave=1,
                target_reference_year=2023,target_incoming_panel=2024,target_incoming_wave=1,
                source_no_december=excluded,source_parity=parity,target_overlap_audit=target_audit,
                source_incoming={k:stage[k] for k in ('domain_people','domain_weight','count_weight_mass',
                    'month_weight_mass','joint_pair_sum','independent_pair_sum','global_multiplier')},
                result=result)


if __name__=='__main__':
    import sys
    print(json.dumps(evaluate(*sys.argv[1:]),sort_keys=True,indent=2))
