"""Predeclared paired diagnostics; no new rollouts, ranking or post-result thresholds."""
import json
from fractions import Fraction as F
from pathlib import Path
from . import design,runner
from .state import require,write_json


def exact_mean(values):return sum((F(x) for x in values),F())/len(values)

def migration_signature(site):
    return sorted((e['tick'],e['origin'],e['destination'],tuple(e['household'])) for e in site['actual_migrations'])


def incentive_decomposition(honest,divert):
    gain=F(divert['executive_first_income'])-F(honest['executive_first_income'])
    loss=F(honest['executive_future_compensation'])-F(divert['executive_future_compensation'])
    margin=F(honest['executive_value'])-F(divert['executive_value'])
    require(margin==loss-gain,'contract incentive decomposition')
    stake_margin=F(honest['executive_stake_diagnostic']['value'])-F(divert['executive_stake_diagnostic']['value'])
    components={k:F(honest['executive_stake_diagnostic'][k])-F(divert['executive_stake_diagnostic'][k]) for k in ('contract','dividends_and_releases','rebates','issuer_financing')}
    require(stake_margin==components['contract']+components['dividends_and_releases']+components['rebates']-components['issuer_financing'],'stake incentive decomposition')
    feasible=F(divert['executive_initial_diversion'])>0
    observed=bool(divert['funded_observations']);removed=bool(divert['actual_removals'])
    if not feasible:classification='unidentified_no_funded_initial_deviation'
    elif margin<0:classification='local_contract_incentive_failure'
    elif margin==0:classification='unidentified_exact_contract_tie'
    elif observed and removed and loss>0:classification='positive_honesty_margin_with_actual_removal'
    else:classification='positive_margin_without_identified_removal_channel'
    return dict(immediate_private_gain=gain,actual_initial_diversion=F(divert['executive_initial_diversion']),discounted_future_compensation_loss=loss,
        honesty_margin=margin,feasible_initial_deviation=feasible,funded_observation=observed,actual_removal=removed,classification=classification,
        stake_inclusive_honesty_margin=stake_margin,stake_margin_components=components,stake_ordering_reversal=stake_margin*margin<0)


def context_result(root,context,decision):
    directory=Path(root);site=context['site'];auth=decision['choices']['12']['primary']
    evaluation={(r,d):runner.read_payoff(directory/'evaluation'/context['id']/f'eval_h12_r{r}_d{int(d)}')['sites'][site] for r in design.REBATES for d in design.FIRST_ACTIONS}
    planning={(r,d,s):runner.read_payoff(directory/'planning'/context['id']/f'plan_h12_s{s}_r{r}_d{int(d)}')['sites'][site] for r in design.REBATES for d in design.FIRST_ACTIONS for s in design.STREAMS}
    response=lambda r:auth['executive_responses'][str(r)]['divert']
    baseline=evaluation[(0,response(0))]
    by_rebate=[]
    for r in design.REBATES:
        chosen=evaluation[(r,response(r))]
        plan_margin=F(auth['executive_responses'][str(r)]['honesty_margin'])
        eval_incentive=incentive_decomposition(evaluation[(r,False)],evaluation[(r,True)])
        stream_incentives=[incentive_decomposition(planning[(r,False,s)],planning[(r,True,s)]) for s in design.STREAMS]
        mean_gain=exact_mean([x['immediate_private_gain'] for x in stream_incentives]);mean_loss=exact_mean([x['discounted_future_compensation_loss'] for x in stream_incentives])
        require(plan_margin==mean_loss-mean_gain,'planning incentive decomposition')
        h1=dict(planning_owner_advantage_over_zero=F(auth['expected'][str(r)]['owner_net'])-F(auth['expected']['0']['owner_net']),
            evaluation_owner_advantage_over_zero=F(chosen['owner_net'])-F(baseline['owner_net']),
            actual_migration_response=migration_signature(chosen)!=migration_signature(baseline),
            any_focal_admission=bool(chosen['actual_migrations'] or baseline['actual_migrations']),
            actual_admissions=len(chosen['actual_migrations']),baseline_admissions=len(baseline['actual_migrations']),
            actual_applications=len(chosen['migration_attempts']),baseline_applications=len(baseline['migration_attempts']))
        h1['exit_identified']=h1['actual_migration_response'] and h1['any_focal_admission']
        by_rebate.append(dict(rebate=r,anticipated_divert=response(r),owner_h1=h1,
            executive_h2=dict(planning_honesty_margin=plan_margin,planning_immediate_gain=mean_gain,planning_future_compensation_loss=mean_loss,
                planning_streams=stream_incentives,evaluation=eval_incentive,
                strict_planning_honesty=plan_margin>0,planning_indifferent=plan_margin==0,
                local_contract_failure=plan_margin<0 and eval_incentive['feasible_initial_deviation'],
                corroborated_honesty_pattern=plan_margin>0 and eval_incentive['classification']=='positive_honesty_margin_with_actual_removal'),
            owner_forecast_error=F(chosen['owner_net'])-F(auth['expected'][str(r)]['owner_net'])))
    selected=auth['selected']['owner']['choice'];h1=by_rebate[selected]['owner_h1']
    return dict(context=context,selected=auth['selected'],by_rebate=by_rebate,
        positive_owner_rebate_strict_advantage=selected>0 and h1['planning_owner_advantage_over_zero']>0,
        selection_by_exact_tie=len(auth['selected']['owner']['ties'])>1,
        primary_electorate=auth['selected']['resident']['electorate'],
        horizon_diagnostic=decision['choices']['24'],stock_zero_diagnostic=decision['choices']['12']['stock0'])


def matched_exit_contrast(open_result,blocked_result):
    require(open_result['context']['seed']==blocked_result['context']['seed'] and open_result['context']['site']==blocked_result['context']['site'],'unmatched exit contrast')
    rows=[]
    for r in design.REBATES:
        a=open_result['by_rebate'][r]['owner_h1'];b=blocked_result['by_rebate'][r]['owner_h1']
        planning=a['planning_owner_advantage_over_zero']-b['planning_owner_advantage_over_zero']
        evaluated=a['evaluation_owner_advantage_over_zero']-b['evaluation_owner_advantage_over_zero']
        rows.append(dict(rebate=r,open_minus_blocked_planning_sharing_advantage=planning,open_minus_blocked_evaluation_sharing_advantage=evaluated,
            open_policy_exit_response=a['exit_identified'],
            local_positive_pattern=r>0 and a['planning_owner_advantage_over_zero']>0 and planning>0 and a['evaluation_owner_advantage_over_zero']>0 and evaluated>0 and a['exit_identified'],
            identification='observed_policy_exit_response' if a['exit_identified'] else 'unidentified_no_observed_policy_exit_response'))
    return dict(seed=open_result['context']['seed'],site=open_result['context']['site'],rows=rows)


def joint_result(root,cell,decisions):
    payoff=runner.read_payoff(Path(root)/'joint'/cell['id']);sites=[]
    for site,objective in enumerate(cell['permutation']):
        auth=decisions[f"s{cell['seed']}_{cell['condition']}_g{site}"]['choices']['12']['primary']
        selected=auth['selected'][objective];r=selected['choice'];d=selected['divert'];pred=auth['expected'][str(r)];actual=payoff['sites'][site]
        key='true' if d else 'false';exec_pred=F(auth['executive_responses'][str(r)]['values'][key])
        errors=dict(owner_net=F(actual['owner_net'])-F(pred['owner_net']),slot0=F(actual['slot_values'][0])-F(pred['slot_values'][0]),
            executive_contract=F(actual['executive_value'])-exec_pred,
            resident={pid:F(actual['resident'][pid]['value'])-F(value) for pid,value in pred['resident'].items()})
        sites.append(dict(site=site,authority_objective=objective,chosen_rebate=r,anticipated_first_divert=d,
            neutral_background_prediction=pred,actual_joint=actual,anticipation_errors=errors,
            interpretation='forecast error under interacting policies; not unilateral regret or equilibrium test'))
    return dict(cell=cell,sites=sites,endpoint_population=payoff['endpoint_population'],actual_births=payoff['actual_births'])


def aggregate(root):
    root=Path(root);decisions={c['id']:json.loads((root/'decisions'/f"{c['id']}.json").read_text()) for c in design.contexts()}
    contexts=[context_result(root,c,decisions[c['id']]) for c in design.contexts()]
    index={c['context']['id']:c for c in contexts}
    contrasts=[matched_exit_contrast(index[f's{seed}_favorable_g{site}'],index[f's{seed}_blocked_exit_g{site}']) for seed in design.SEEDS for site in range(3)]
    joints=[joint_result(root,c,decisions) for c in design.joint_cells()]
    result=dict(scope='two fixed-fertility state seeds; paired finite local and simultaneous-policy evidence; no constitution/ESS/general population ranking',
        seeds=list(design.SEEDS),probability=design.PROBABILITY,branch_worlds=960,branch_ticks=15840,separate_warmup_ticks=24,
        contexts=contexts,matched_exit_contrasts=contrasts,joint_worlds=joints,
        limitations=['planning uses two coarse streams and fixed honest continuation','common initial RNG streams are not event-indexed exogenous shocks','executive primary choice is contract-only; stake financial score is diagnostic','owner successor claims and mortal voter utilities have different stipulated horizons','no pooled n=960 statistical independence or universal Yarvin conclusion'])
    write_json(root/'aggregate.json.gz',result)
    compact=dict(contexts=len(contexts),joint_worlds=len(joints),branch_ticks=15840,warmup_ticks=24,
        positive_owner_rebate_contexts=sum(c['selected']['owner']['choice']>0 for c in contexts),
        strictly_advantageous_positive_owner_rebate_contexts=sum(c['positive_owner_rebate_strict_advantage'] for c in contexts),
        matched_h1_positive_patterns=sum(r['local_positive_pattern'] for c in contrasts for r in c['rows']),
        h1_unidentified_policy_contrasts=sum(not r['open_policy_exit_response'] for c in contrasts for r in c['rows'] if r['rebate']>0),
        h2_local_contract_failures=sum(r['executive_h2']['local_contract_failure'] for c in contexts for r in c['by_rebate']),
        h2_corroborated_honesty_patterns=sum(r['executive_h2']['corroborated_honesty_pattern'] for c in contexts for r in c['by_rebate']),
        counts_are_paired_descriptions_not_independent_samples=True)
    write_json(root/'summary.json',compact);return compact
