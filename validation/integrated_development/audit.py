"""Independent numerical observations; intentionally does not trust world.check()."""
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
import hashlib
import json

EVENT_STREAMS = ('integrated_events', 'mechanism_events', 'circular_events',
                 'conflict_events', 'strategic_events', 'resistance_events',
                 'social_events', 'reproductive_events', 'trait_events',
                 'social_trait_events', 'reproductive_trait_events')


def json_safe(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}
    if isinstance(value, (tuple, list, set)):
        return [json_safe(v) for v in value]
    return value


def physical_inventory(world):
    """Debt claims are not food; physical claim/treaty escrows are."""
    return (sum(g['biomass'] for g in world.groups)
            + sum(s['bank'] for s in world.societies)
            + sum(p.food for p in world.people.values())
            + sum(sum(t['escrow'].values()) for t in getattr(world, 'treaties', []))
            + sum(sum(pool.values()) for pool in getattr(world, 'claim_escrow', [])))


def snapshot(world):
    return json_safe(dict(tick=world.tick, config=asdict(world.config),
        people={pid: asdict(p) for pid, p in world.people.items()},
        groups=world.groups, societies=world.societies,
        resources=[s.report() for s in world.resource_states],
        outflows=world.outflows, inventory=physical_inventory(world),
        growth=world.growth_total,
        claims=world.claim_report() if hasattr(world, 'claim_report') else None))


def digest(value):
    return hashlib.sha256(json.dumps(json_safe(value), sort_keys=True,
                         separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def events(world):
    return {name: list(getattr(world, name, [])) for name in EVENT_STREAMS}


def activation(world):
    """Event counts are witnesses of occurrence, not proof of the named outcome."""
    return {name: dict(Counter(e.get('event', e.get('kind', 'untyped'))
                              for e in rows)) for name, rows in events(world).items()}


def numerical_audit(world):
    inventory = physical_inventory(world)
    balance = inventory + sum(world.outflows.values()) - world.initial_inventory - world.growth_total
    assert balance == 0, ('independent food/biomass conservation', balance)
    assert inventory == world.inventory(), ('inventory scope mismatch', inventory, world.inventory())
    assert all(type(p.food) is int and p.food >= 0 for p in world.people.values())
    assert all(s['bank'] >= 0 for s in world.societies)
    assert all(not p.food for p in world.people.values() if not p.alive)
    assert len(world.living()) == sum(s['initial_population'] + s['births'] - s['deaths']
                                     for s in world.societies)
    assert not (set(getattr(world, 'circular_reserved', ())) & set(getattr(world, '_worked_this_tick', ())))
    assert not (set(getattr(world, '_displaced', ())) & set(getattr(world, '_worked_this_tick', ())))
    assert not (set(getattr(world, 'circular_reserved', ())) & set(getattr(world, '_displaced', ())))
    for state in world.resource_states:
        stocks = ('virgin', 'extracted', 'refined', 'scrap', 'dispersed', 'inaccessible')
        actual = sum(getattr(state, k) for k in stocks) + sum(e.mass for e in state.equipment)
        assert state.initial_energy + state.cumulative_delivered == (state.storage + state.available_energy + state.cumulative_used + state.cumulative_spill), 'independent energy conservation'
        assert state.heat_rejected == state.cumulative_used, 'independent rejected heat conservation'
        assert actual == state.initial_mass, ('independent material conservation', actual, state.initial_mass)
        assert all(getattr(state, k) >= 0 for k in stocks)
    for person in world.living():
        assert world.groups[person.group]['society'] == person.society
        for name in ('genomes', 'social_genomes', 'reproductive_genomes'):
            assert person.pid in getattr(world, name), ('missing trait identity', name, person.pid)
    return dict(food_biomass_balance=balance, inventory=inventory,
                population=len(world.living()), material_balances_zero=True,
                exclusive_industry_harvest=True, excluded_combat_harvest=True)
