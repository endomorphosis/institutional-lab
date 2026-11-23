"""One-phase household grants: stock-conserving treasury vs exact outside match."""
from collections import Counter
from copy import deepcopy
from fractions import Fraction
import json

from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.integrated_ledger import AdapterLedger
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.migration_capacity_intervention import contrast, outcomes
from institutional_lab.multilevel import REGIMES
from institutional_lab.paired_exit_assay import _digest, _rng_states
from validation.opening_exit_opportunity.assay import opening_rows

ARMS = ('none', 'external', 'treasury')
CAP = 8


def plan(world, cap=CAP):
    """Freeze a whole-household payout plan before any treatment or request."""
    if type(cap) is not int or cap < 0:
        raise ValueError('Nonnegative integer site cap required')
    floor = world.config.treasury_reserve + world.config.governance_food
    budget = {g: min(cap, max(0, s['bank'] - floor)) for g,s in enumerate(world.societies)}
    eligible = {(r['origin'], tuple(r['household'])) for r in opening_rows(world)
                if r['margin'] is not None and Fraction(r['margin']) > 0}
    grants = []
    for origin, household in sorted(eligible):
        bank = world.groups[origin]['society']
        deficits = [(pid, max(0, world.config.admission_meal_reserve
                              + (world._movement_fee() if world.people[pid].age >= world.config.maturity else 0)
                              - world.people[pid].food)) for pid in household]
        amount = sum(x for _,x in deficits)
        if not amount or amount > budget[bank]:
            continue
        budget[bank] -= amount
        grants.extend(dict(payer=bank, origin=origin, household=list(household), pid=pid, amount=x)
                      for pid,x in deficits if x)
    return grants


def pay(world, grants, arm):
    if arm not in ARMS:
        raise ValueError('Unknown financing arm')
    transfers = [] if arm == 'none' else grants
    total = sum(g['amount'] for g in transfers)
    outside = total if arm == 'external' else 0
    before = world.inventory()
    original = world.initial_inventory
    ledger = AdapterLedger()
    token = ledger.begin(dict(world._accounts(), outside_readiness=outside))
    for g in transfers:
        pid, bank, amount = g['pid'], g['payer'], g['amount']
        source = 'outside_readiness'
        if arm == 'treasury':
            source = 'bank:' + str(bank)
            world.societies[bank]['bank'] -= amount
            if world.societies[bank]['bank'] < world.config.treasury_reserve + world.config.governance_food:
                raise ArithmeticError('Grant touched protected floor')
        world.people[pid].food += amount
        ledger.record(world.tick, source, 'person:' + str(pid), amount, 'readiness_transfer')
    ledger.reconcile(token, dict(world._accounts(), outside_readiness=0),
                     tick=world.tick, phase='pre_migration_readiness')
    world.initial_inventory += outside
    if world.inventory() != before + outside or world.initial_inventory != original + outside:
        raise ArithmeticError('Financing inventory mismatch')
    world.check()
    return ledger.report()


class FinancingWorld(IntegratedSocietyWorld):
    def __init__(self, *args, cap=CAP, **kwargs):
        super().__init__(*args, **kwargs)
        self.cap = cap
        self.financing_phases = []

    def _migration_phase(self):
        grants = plan(self, self.cap)
        start = len(self.mechanism_events)
        rng = _rng_states(self)
        stocks = [s['bank'] for s in self.societies]
        branches = {}
        for arm in ARMS[1:]:
            branch = deepcopy(self, {id(self.technology): self.technology,
                                     id(self.financing_phases): []})
            journal = pay(branch, grants, arm)
            private = {p.pid:p.food for p in branch.living()}
            funded = [branch.governance_funded(g) for g in range(len(branch.groups))]
            if funded != [self.governance_funded(g) for g in range(len(self.groups))]:
                raise ArithmeticError('Transfer rewrote prior governance funding')
            banks = [s['bank'] for s in branch.societies]
            inventory = branch.inventory()
            IntegratedSocietyWorld._migration_phase(branch)
            out = outcomes(branch, start)
            if inventory - branch.inventory() != out['food_cost'] or _rng_states(branch) != rng:
                raise ArithmeticError('Unexpected migration stock loss or RNG consumption')
            branch.check()
            branches[arm] = dict(outcome=out, private=private, banks=banks, journal=journal)
        external, treasury = (branches[a] for a in ARMS[1:])
        if external['private'] != treasury['private'] or external['banks'] != stocks:
            raise ArithmeticError('Payees and initial private stock must match exactly')
        paid_by = Counter()
        for g in grants:
            paid_by[g['payer']] += g['amount']
        if treasury['banks'] != [v - paid_by[i] for i,v in enumerate(stocks)]:
            raise ArithmeticError('Unexpected bank incidence')
        result = super()._migration_phase()
        self.financing_phases.append(dict(
            tick=self.tick, grants=grants, opening_banks=stocks,
            baseline=outcomes(self, start), external=external, treasury=treasury))
        return result


def run(seed, environment, *, cap=CAP, ticks=12):
    if (type(seed) is not int or type(ticks) is not int or not 1 <= ticks <= 12
            or environment not in ('abundant', 'constrained')):
        raise ValueError('Invalid financing design')
    cfg = IntegratedConfig(**dict(SETTINGS, environment=environment, horizon=ticks, exit_enabled=True))
    world = FinancingWorld(seed=seed, config=cfg, regimes=REGIMES, cap=cap)
    control = IntegratedSocietyWorld(seed=seed, config=cfg, regimes=REGIMES)
    for _ in range(ticks):
        world.step()
        control.step()
        if world.report() != control.report() or _rng_states(world) != _rng_states(control):
            raise ArithmeticError('The baseline path changed')
    return world.financing_phases


def summarize(phases):
    views = {a: Counter() for a in ARMS}
    effects = {a: Counter() for a in ('external_vs_none','treasury_vs_none','treasury_vs_external')}
    payer = Counter()
    newly_public_rejected = 0
    for p in phases:
        outs = dict(none=p['baseline'], **{a:p[a]['outcome'] for a in ARMS[1:]})
        for g in p['grants']:
            payer[str(g['payer'])] += g['amount']
        payees = {g['pid'] for g in p['grants']}
        for a,o in outs.items():
            movers = {pid for m in o['moves'] for pid in m['household']}
            views[a].update(dict(household_moves=o['household_moves'], person_moves=o['person_moves'],
                                 transport_food=o['food_cost'], payee_person_moves=len(movers & payees),
                                 payee_persons=len(payees),
                                 public_liquidity_rejections=o['rejection_reasons'].get(
                                     'admission:current_public_liquidity', 0)))
        for k in effects:
            right,left = k.split('_vs_')
            d = contrast(outs[left], outs[right])
            effects[k].update(dict(added_people=len(d['added_movers']), lost_people=len(d['lost_movers']),
                                   rerouted_people=len(d['switched_destinations']),
                                   net_people=d['person_move_difference']))
        ext = {(tuple(m['household']),m['destination']) for m in outs['external']['moves']}
        blocked = {(tuple(r['household']),r['destination']) for r in outs['treasury']['requests']
                   if r['reason'] == 'admission:current_public_liquidity'}
        newly_public_rejected += len(ext & blocked)
    return dict(phase_count=len(phases), paid_food_by_site=dict(sorted(payer.items())),
                phases_with_payment=sum(bool(p['grants']) for p in phases),
                arm_totals={k:dict(v) for k,v in views.items()},
                person_transitions={k:dict(v) for k,v in effects.items()},
                external_commit_routes_rejected_public_liquidity_under_treasury=newly_public_rejected)


def evaluate():
    cases = []
    all_phases = []
    for env in ('abundant', 'constrained'):
        for seed in (0, 1):
            phases = run(seed, env)
            all_phases.extend(phases)
            cases.append(dict(environment=env, seed=seed, phase_sha256=_digest(phases),
                              summary=summarize(phases)))
    return dict(schema='institutional-lab/treasury-exit-readiness/v1', cap_food_per_bank=CAP,
                arms=list(ARMS), horizon=12, summary=summarize(all_phases), cases=cases,
                scope='Common phase openings; exact same private grants in both funded arms. '
                      'Treasury grants debit origin banks; external grants add real modeled stock. '
                      'Only the unassisted path continues. No empirical, welfare or regime-ranking claim.')


if __name__ == '__main__':
    print(json.dumps(evaluate(), separators=(',', ':')))
