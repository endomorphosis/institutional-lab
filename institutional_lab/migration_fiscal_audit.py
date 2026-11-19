"""Read-only fiscal accounting of frozen finite-budget simulator paths."""
from collections import Counter
import json
from .budgeted_migration_policy import BudgetWorld
from .budget_allocation_comparator import StockBudgetWorld
from .integrated_society import IntegratedConfig
from .exit_placement_assay import SETTINGS
from .multilevel import REGIMES
from .paired_exit_assay import _digest, _rng_states

RECEIPTS = ('executive_stipend', 'executive_diversion', 'cash_dividend', 'claim_escrow_release')
POLICIES = ('no_grant', 'readiness', 'lowest_private_stock')


def bank_flows(events, site):
    """Named journal flows only; no inferred balancing receipt is created."""
    account = 'bank:'+str(site)
    incoming, outgoing = Counter(), Counter()
    for row in events:
        if row['destination'] == account: incoming[row['cause']] += row['amount']
        if row['source'] == account: outgoing[row['cause']] += row['amount']
    return dict(incoming= dict(sorted(incoming.items())), outgoing=dict(sorted(outgoing.items())))


def run_case(seed, environment, policy):
    if policy not in POLICIES: raise ValueError('Unknown policy')
    cls = StockBudgetWorld if policy == 'lowest_private_stock' else BudgetWorld
    budget = 0 if policy == 'no_grant' else 120
    world = cls(seed=seed, external_budget=budget, config=IntegratedConfig(**dict(
        SETTINGS, environment=environment, horizon=12, exit_enabled=True)), regimes=REGIMES)
    origins = {p.pid:p.group for p in world.living()}
    executives = sorted({p for p in world.executives if p is not None})
    beneficiaries = sorted({s.beneficiary for book in world.claim_books for s in book.slots if s.beneficiary is not None})
    departed = set(); ticks = []; tax_cells = Counter(); receipts = Counter(); fixed_receipts = Counter()
    original = world.initial_inventory
    for tick in range(1,13):
        opening = [s['bank'] for s in world.societies]
        cursor = len(world.adapter_ledger.events)
        world.step(); world.check()
        if world.inventory()+sum(world.outflows.values())+world.external_remaining != original+world.growth_total+budget:
            raise ArithmeticError('Combined conservation failure')
        events = world.adapter_ledger.events[cursor:]
        grants = world.budget_history[-1]['grants']
        sites = []
        for site in range(3):
            flow = bank_flows(events,site)
            injected = sum(g['amount'] for g in grants if g['account']=='bank:'+str(site))
            closing = world.societies[site]['bank']
            residual = closing-opening[site]-injected-sum(flow['incoming'].values())+sum(flow['outgoing'].values())
            sites.append(dict(site=site, opening=opening[site], closing=closing, direct_external_bank_grant=injected,
                              **flow, inherited_unclassified_net_stock_change=residual))
        for row in events:
            if row['cause']=='explicit_private_tax':
                pid=int(row['source'].split(':')[1]); site=int(row['destination'].split(':')[1])
                origin=origins.get(pid,-1)
                # Tax settles before this tick's migration; departed contains prior completed moves only.
                tax_cells[(origin,site,pid in departed)] += row['amount']
            if row['cause'] in RECEIPTS and row['destination'].startswith('person:'):
                pid=int(row['destination'].split(':')[1]); amount=row['amount']
                receipts[row['cause']] += amount
                for label,ids in (('initial_executives',executives),('initial_claim_beneficiaries',beneficiaries)):
                    if pid in ids: fixed_receipts[(label,row['cause'])] += amount
        for event in world.mechanism_events:
            if event['event']=='migration_committed' and event['tick']==tick:
                departed.update(event['household'])
        ticks.append(dict(tick=tick,sites=sites))
    totals = []
    for site in range(3):
        rows=[t['sites'][site] for t in ticks]; incoming=Counter();outgoing=Counter()
        for row in rows: incoming.update(row['incoming']);outgoing.update(row['outgoing'])
        totals.append(dict(site=site,opening=rows[0]['opening'],closing=rows[-1]['closing'],
            direct_external_bank_grant=sum(r['direct_external_bank_grant'] for r in rows),
            incoming=dict(sorted(incoming.items())),outgoing=dict(sorted(outgoing.items())),
            inherited_unclassified_net_stock_change=sum(r['inherited_unclassified_net_stock_change'] for r in rows)))
    return dict(seed=seed,environment=environment,policy=policy,ticks=ticks,site_totals=totals,
        initial_executives=executives,initial_claim_beneficiaries=beneficiaries,
        actual_person_receipts=dict(sorted(receipts.items())),
        fixed_identity_receipts=[dict(cohort=k[0],cause=k[1],amount=v) for k,v in sorted(fixed_receipts.items())],
        explicit_tax_cells=[dict(initial_site=k[0],receiving_site=k[1],previously_completed_move=k[2],amount=v) for k,v in sorted(tax_cells.items())],
        released=budget-world.external_remaining,unused_escrow=world.external_remaining,
        person_moves=sum(len(e['household']) for e in world.mechanism_events if e['event']=='migration_committed'),
        observation_sha256=_digest(world.observations),final_rng_sha256=_digest(_rng_states(world)),
        adapter_journal_sha256=_digest(world.adapter_ledger.report()),external_journal_sha256=_digest(world.external_journal.report()))


def evaluate():
    return dict(schema='institutional-lab/migration-fiscal-audit/v1',ticks=12,
        cases=[run_case(s,e,p) for e in ('abundant','constrained') for s in (0,1) for p in POLICIES],
        scope='Actual transfers and government stock, not owner equity/profit. Direct external grants separately booked; '
        'fungibility prevents excluding indirect subsidy effects from cash payouts. Fixed initial receipt cohorts can overlap. '
        'Inherited unclassified net change is a measured residual, not invented revenue. No extraction-policy intervention or causal exit-deterrence claim.')

if __name__=='__main__':print(json.dumps(evaluate(),indent=2))
