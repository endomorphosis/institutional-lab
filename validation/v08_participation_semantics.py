"""Independent v0.8 participation/guard forecast interpretation checks.

The reference expectation enumerates individual Bernoulli configurations with
Fractions, rather than reusing the implementation's binomial summation. These
finite executable checks are not a Lean refinement or whole transition-kernel
proof. Run from any directory: python validation/v08_participation_semantics.py.
"""
from copy import deepcopy
from fractions import Fraction as F
from functools import lru_cache
from itertools import product
from pathlib import Path
import hashlib
import json
import math
import pickle
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
ENGINE_SOURCE = ROOT/'institutional_lab/resistance.py'
ENGINE_SHA_AT_IMPORT = hashlib.sha256(ENGINE_SOURCE.read_bytes()).hexdigest()
from institutional_lab.resistance import ResistanceConfig, ResistanceWorld

COUNTS = dict(contest_grid=0, bernoulli_binomial_equalities=0,
              valid_actor_forecasts=0, whole_state_purity_checks=0,
              signed_benefit_forecasts=0, affordability_fine_cases=0,
              guard_offer_counterfactuals=0, positive_guard_reform_values=0,
              positive_guard_joining_options=0, unavailable_guard_joining_options=0,
              guard_offer_refusals=0, paid_guard_forecasts=0, rejected_input_purity_checks=0,
              mobilization_actor_exclusions=0)
MAX_ERROR = 0.
Q_GRID = tuple(map(F, (0, F(1, 8), F(1, 4), F(1, 2), F(3, 4), F(7, 8), 1)))


def close(actual, expected):
    global MAX_ERROR
    expected = float(expected)
    assert math.isfinite(actual), ('nonfinite result', actual)
    MAX_ERROR = max(MAX_ERROR, abs(actual-expected))
    assert math.isclose(actual, expected, rel_tol=1e-12, abs_tol=1e-12), (actual, expected)


def exact_contest(supporters, guards, elites):
    supporters = F(supporters)
    defense = 1+2*guards+F(elites, 4)
    return supporters**2/(supporters**2+defense**2)


@lru_cache(None)
def enumerated_expectations(n, q, guards, elites):
    """Enumerate 2**n individual action vectors; no binomial shortcut."""
    abstain = join = F(0)
    total_mass = F(0)
    for choices in product((False, True), repeat=n):
        mass = F(1)
        for choice in choices:
            mass *= q if choice else 1-q
        total_mass += mass
        k = sum(choices)
        abstain += mass*exact_contest(k, guards, elites)
        join += mass*exact_contest(k+1, guards, elites)
    assert total_mass == 1
    return abstain, join


def adults(world, society):
    return [p for p in world.people.values() if p.alive and p.society == society
            and p.age >= world.config.maturity]


def elite_ids(world, society):
    ruler = world.societies[society]['controller']
    shares = world.societies[society]['holdings']
    return {p.pid for p in adults(world, society) if p.pid == ruler or shares.get(p.pid, 0)>0}


def reference_forecast(world, pid, society, peers, guards):
    """Own payoffs at a single subjective context; valid adult opposition actor."""
    actor = world.people[pid]
    controller = world.societies[society]['controller']
    candidates = {p.pid for p in adults(world, society)}-{controller, pid}
    assert actor.alive and actor.society == society
    assert actor.age >= world.config.maturity and pid != controller
    assert 0 <= guards <= len(candidates)
    n = len(candidates)-guards
    contacts = [p for p in peers if p != pid and world.people[p].alive
                and world.people[p].society == society and p != controller]
    q = (sum(F(world.political_states[p]['grievance'])/2+
             F(int(world.political_states[p]['last_join']), 2) for p in contacts)/len(contacts)
         if contacts else F(0))
    pa, pj = enumerated_expectations(n, q, guards, len(elite_ids(world, society)))
    state, config = world.political_states[pid], world.config
    benefit = F(config.resistance_benefit)*F(state['grievance'])-2*world._political_rents[pid]
    expressive = F(config.resistance_norm_weight)*F(state['resistance_norm'])*F(state['grievance'])
    cap = min(config.repression_fine, max(0, actor.food-config.resistance_cost-2))
    sanction = (1-pj)*cap if guards else F(0)
    u_join = pj*benefit+expressive-config.resistance_cost-sanction
    u_abstain = pa*benefit
    return dict(belief=q, p_abstain=pa, p_join=pj, marginal_pivotality=pj-pa,
                benefit=benefit, expressive=expressive, cost=config.resistance_cost,
                sanction_cap=cap, expected_sanction=sanction, net=u_join-u_abstain,
                affordable=actor.food >= 2+config.resistance_cost)


def check_forecast(world, pid, society, peers, guards):
    before = pickle.dumps(world, protocol=5)
    actual = world.participation_incentive(pid, society, peers=peers, loyal_security=guards)
    repeat = world.participation_incentive(pid, society, peers=peers, loyal_security=guards)
    assert actual == repeat
    assert pickle.dumps(world, protocol=5) == before, 'forecast mutated world/RNG state'
    COUNTS['whole_state_purity_checks'] += 1
    reference = reference_forecast(world, pid, society, peers, guards)
    for key, expected in reference.items():
        if key == 'affordable':
            assert actual[key] == expected
        else:
            close(actual[key], expected)
    assert 0 <= actual['p_abstain'] <= actual['p_join'] <= 1+1e-12
    COUNTS['valid_actor_forecasts'] += 1
    return actual


def set_belief_signal(world, ids, q):
    for pid in ids:
        joined = q>F(1,2)
        world.political_states[pid]['last_join'] = joined
        world.political_states[pid]['grievance'] = float(2*q-int(joined))


def fixture(n, guards, society=0, **kwargs):
    config = ResistanceConfig(groups_per_society=1, founders_per_group=n+guards+2,
        initial_food=12, resistance_norm_weight=2, resistance_benefit=8, repression_fine=3,
        **kwargs)
    world = ResistanceWorld(8, config)
    controller = world.societies[society]['controller']
    opposition = [p.pid for p in adults(world, society) if p.pid != controller]
    focal, guard_ids, others = opposition[0], opposition[1:guards+1], opposition[guards+1:]
    assert len(others)==n and len(guard_ids)==guards
    world.political_states[focal]['grievance'] = .75
    world.political_states[focal]['resistance_norm'] = .5
    world._political_rents[focal] = 2
    return world, focal, guard_ids, others


def contest_and_distribution_checks():
    for supporters, guards, elites in product((F(k,4) for k in range(33)), range(4), range(5)):
        actual = ResistanceWorld.contest_probability(float(supporters), guards, elites)
        close(actual, exact_contest(supporters, guards, elites))
        assert 0 <= actual <= 1
        assert ResistanceWorld.contest_probability(float(supporters), guards+1, elites) <= actual
        COUNTS['contest_grid'] += 1
    for supporters in (1e100, 1e200, 1e308):
        actual = ResistanceWorld.contest_probability(supporters, 2, 3)
        assert math.isfinite(actual) and 0 <= actual <= 1
    for n, q, guards, elites in product(range(8), Q_GRID, range(4), range(5)):
        enum_a, enum_j = enumerated_expectations(n,q,guards,elites)
        binomial_a = sum(F(math.comb(n,k))*q**k*(1-q)**(n-k)*exact_contest(k,guards,elites)
                         for k in range(n+1))
        binomial_j = sum(F(math.comb(n,k))*q**k*(1-q)**(n-k)*exact_contest(k+1,guards,elites)
                         for k in range(n+1))
        assert (enum_a,enum_j)==(binomial_a,binomial_j)
        assert 0 <= enum_a <= enum_j <= 1
        COUNTS['bernoulli_binomial_equalities'] += 1


def participation_checks():
    for society, n, guards in product(range(3), range(7), range(3)):
        world, focal, guard_ids, others = fixture(n,guards,society)
        for q in (Q_GRID if n else (F(0),)):
            set_belief_signal(world, others, q)
            set_belief_signal(world, guard_ids, F(1))
            actual = check_forecast(world,focal,society,others,guards)
            close(actual['belief'],q)
    for guards in range(3):
        world,focal,guard_ids,others = fixture(3,guards)
        set_belief_signal(world,others,F(1,2))
        world._political_rents[focal] = 10
        result = check_forecast(world,focal,0,others,guards)
        assert result['benefit']==-14 and result['net']<0
        COUNTS['signed_benefit_forecasts'] += 1
        for food in range(7):
            # A conserved fixture alteration, not exogenous food creation.
            world.societies[0]['bank'] += world.people[focal].food-food
            world.people[focal].food = food
            value = check_forecast(world,focal,0,others,guards)
            assert value['sanction_cap']==min(3,max(0,food-3))
            assert value['affordable']==(food>=3)
            COUNTS['affordability_fine_cases'] += 1


def guard_checks():
    purchased = 0
    for society, benefit, food in product(range(3),(0,8,40),(2,30)):
        config = ResistanceConfig(groups_per_society=1, founders_per_group=8, initial_food=food,
            security_wage=1, repression_cost=1, concession_budget=0, resistance_benefit=benefit,
            resistance_norm_weight=0, security_capacity=3)
        world = ResistanceWorld(2,config)
        for person in adults(world,society):
            world.political_states[person.pid]['grievance'] = .75
            world.political_states[person.pid]['last_join'] = False
            world.political_contacts[person.pid] = [p.pid for p in adults(world,society) if p.pid != person.pid]
        for pid in elite_ids(world,society):
            world._political_rents[pid] = 20
        before = deepcopy(world)
        paid_guards = world._respond(society)
        offers = [event for event in world.resistance_events if event['event']=='security_offer']
        planned = []
        opposition = [p for p in adults(before,society) if p.pid != before.societies[society]['controller']]
        expected_support = sum(F(before.political_states[p.pid]['grievance'])/2 for p in opposition)
        for offer in offers:
            pid = offer['pid']
            peers = [p for p in before.political_contacts[pid] if p not in planned]
            reference = reference_forecast(before,pid,society,peers,len(planned))
            defense_delta = exact_contest(expected_support,len(planned),len(elite_ids(before,society)))-exact_contest(expected_support,len(planned)+1,len(elite_ids(before,society)))
            joining_option = max(F(0),reference['net']) if reference['affordable'] else F(0)
            alternative = defense_delta*reference['benefit']+joining_option
            close(offer['marginal_defense'],defense_delta)
            close(offer['joining_option'],joining_option)
            close(offer['alternative'],alternative)
            assert offer['loyal_value']==offer['wage']==config.security_wage
            assert offer['willing']==(F(config.security_wage)>=alternative)
            COUNTS['guard_offer_counterfactuals'] += 1
            COUNTS['positive_guard_reform_values'] += int(reference['benefit']>0)
            COUNTS['positive_guard_joining_options'] += int(joining_option>0)
            COUNTS['unavailable_guard_joining_options'] += int(reference['net']>0 and not reference['affordable'])
            COUNTS['guard_offer_refusals'] += int(not offer['willing'])
            if offer['willing']:
                planned.append(pid)
        response = next(event for event in world.resistance_events if event['event']=='ruler_response')
        selected = response['selected']
        if not paid_guards:
            assert selected['kind']=='none' and not selected['funding']
            assert before.inventory()==world.inventory()
            assert world.resistance_metrics['security_contracts']==0
            assert world.resistance_metrics['repression_spending']==0
            world.check()
            continue
        assert selected['kind']=='security'
        assert sum(selected['funding'].values())==len(paid_guards)*(config.security_wage+config.repression_cost)
        assert before.inventory()-world.inventory()==len(paid_guards)*config.repression_cost
        for pid in paid_guards:
            assert world.people[pid].food-before.people[pid].food==config.security_wage
        purchased += len(paid_guards)
        for person in adults(world,society):
            if person.pid == world.societies[society]['controller'] or person.pid in paid_guards:
                continue
            peers = [pid for pid in world.political_contacts[person.pid] if pid not in paid_guards]
            check_forecast(world,person.pid,society,peers,len(paid_guards))
            COUNTS['paid_guard_forecasts'] += 1
        world.check()
    assert purchased>0
    assert COUNTS['positive_guard_reform_values']>0
    assert COUNTS['positive_guard_joining_options']>0
    assert COUNTS['guard_offer_refusals']>0
    assert COUNTS['unavailable_guard_joining_options']>0


def mobilization_and_domain_checks():
    world, focal, guards, others = fixture(3,1)
    controller = world.societies[0]['controller']
    child = others.pop()
    world.people[child].age = 0
    # Low instrumental/expressive gains ensure the test does not force a contest.
    for person in adults(world,0):
        world.political_states[person.pid]['grievance'] = 0.
        world.political_states[person.pid]['last_join'] = False
        world.political_states[person.pid]['resistance_norm'] = 0.
        world.political_contacts[person.pid] = list(guards)
    set_belief_signal(world,guards,F(1))
    world._mobilize(0,guards)
    events = [event for event in world.resistance_events if event['event']=='participation']
    expected = {p.pid for p in adults(world,0)}-{controller,*guards}
    assert {event['pid'] for event in events}==expected
    assert all(event['belief']==0 and not event['joined'] for event in events)
    COUNTS['mobilization_actor_exclusions'] += 3  # child, incumbent, paid guard
    observations = {}
    outsider = next(p.pid for p in world.people.values() if p.society != 0)
    invalid_calls = (
        ('child',dict(pid=child,society=0)),
        ('incumbent',dict(pid=controller,society=0)),
        ('duplicate_peers',dict(pid=focal,society=0,peers=[others[0],others[0]])),
        ('self_peer',dict(pid=focal,society=0,peers=[focal])),
        ('child_peer',dict(pid=focal,society=0,peers=[child])),
        ('outsider_peer',dict(pid=focal,society=0,peers=[outsider])),
        ('excess_guards',dict(pid=focal,society=0,loyal_security=len(adults(world,0)))),
        ('invalid_society',dict(pid=focal,society=-1)),
        ('invalid_person',dict(pid=-1,society=0)),
        ('boolean_guards',dict(pid=focal,society=0,loyal_security=True)),
        ('negative_guards',dict(pid=focal,society=0,loyal_security=-1)))
    for label,kwargs in invalid_calls:
        before = pickle.dumps(world,protocol=5)
        try:
            world.participation_incentive(**kwargs)
        except ValueError:
            observations[label] = 'rejected'
        else:
            raise AssertionError(('invalid forecast input accepted',label))
        assert pickle.dumps(world,protocol=5)==before
        COUNTS['rejected_input_purity_checks'] += 1
    return observations


def main():
    contest_and_distribution_checks()
    participation_checks()
    guard_checks()
    domain = mobilization_and_domain_checks()
    assert hashlib.sha256(ENGINE_SOURCE.read_bytes()).hexdigest()==ENGINE_SHA_AT_IMPORT, 'engine changed during check; rerun'
    result = dict(status='passed',checks=COUNTS,max_absolute_float_error=MAX_ERROR,
        probability_grid=[str(q) for q in Q_GRID], enumerated_other_count_range=[0,7],
        engine_source_sha256=ENGINE_SHA_AT_IMPORT,
        public_forecast_domain_probes=domain,
        exact_relation='Finite independent Fraction enumeration matches binomial participation forecasts on valid adult-opposition fixtures; net equals U(join)-U(abstain) with zero abstention sanction/selective increment.',
        limits=[
            'The q in this script is a Bernoulli belief, not the positive probability denominator called scale in Lean.',
            'Float agreement uses 1e-12 tolerance; this is not source refinement or a whole stochastic-kernel proof.',
            'Guard response is a declared heuristic: defense is evaluated at mean support, not the expectation of the nonlinear contest over support; the joining option is evaluated separately.',
            'Participation fixtures pass peer lists explicitly excluding fixed guard identities; paid-guard fixtures separately verify payment. The public forecast receives only a guard count and cannot itself infer/filter guard IDs; no guarantee is claimed for arbitrary callers or inputs.',
            'No equilibrium learning, objective belief calibration, regime-collapse, fixation, ESS or empirical political inference is established.'])
    output = Path(__file__).with_name('v08-participation-semantics.json')
    output.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    main()
