"""Finite precommitted policies, not an equilibrium or optimal-control solver.

Each tuple is (rebate, original actor PID, diversion schedule, restrict exit).
Strategies are identity-contingent: a reappointed original actor resumes its
schedule; an intervening successor never inherits the deviation instruction.
Immutable tuples prevent a focal branch from silently changing rival policies.
"""
from fractions import Fraction as F

SCHEDULES = ('honest', 'first', 'repeated', 'delayed2')

def validate_profile(profile):
    if type(profile) is not tuple or len(profile)!=3:
        raise ValueError('immutable three-site profile required')
    for policy in profile:
        if type(policy) is not tuple or len(policy)!=4:
            raise ValueError('immutable four-field policy required')
        rebate, actor, schedule, restrict = policy
        if type(rebate) is not int or rebate not in (0,1,2):
            raise ValueError('rebate menu')
        if actor is not None and (type(actor) is not int or actor<0):
            raise ValueError('original actor PID')
        if schedule not in SCHEDULES or type(restrict) is not bool:
            raise ValueError('schedule or restriction menu')
    return profile

def actions_at(profile, relative_tick):
    validate_profile(profile)
    if type(relative_tick) is not int or relative_tick<1:
        raise ValueError('positive relative tick')
    result=[]
    for rebate, actor, schedule, restrict in profile:
        divert=(schedule=='repeated' or schedule=='first' and relative_tick==1
                or schedule=='delayed2' and relative_tick==2)
        action=dict(rebate=rebate, divert=divert, divert_actor=actor)
        if restrict: action['restrict_exit']=True
        result.append(action)
    return result

def unilateral(profile, site, policy):
    validate_profile(profile)
    if type(site) is not int or site not in range(3):
        raise ValueError('focal site')
    changed=profile[:site]+(policy,)+profile[site+1:]
    validate_profile(changed)
    assert all(changed[i]==profile[i] for i in range(3) if i!=site)
    return changed

def original_actor_financial_value(receipts, pid, first_tick, horizon):
    """Actual own financial flows, no heir/escrow or arbitrary reputation bonus.

    Not full utility: consumption, mortality and terminal holdings are reported
    separately. Direct movement payments reduce this financial objective.
    """
    total=F(0)
    for row in receipts:
        offset=row['tick']-first_tick
        if row.get('pid')!=pid or not 0<=offset<horizon:continue
        event=row.get('event',row.get('kind'))
        if event in ('executive_stipend','executive_diversion','dividend',
                     'claim_escrow_release','resident_rebate'):
            total+=F(19,20)**offset*F(row['amount'])
        elif event=='financing_contribution':
            total-=F(19,20)**offset*F(row['amount'])
        elif event=='personal_food_flow' and row.get('kind')=='migration_cost':
            total-=F(19,20)**offset*F(row['debit'])
    return total
