"""Prospective common physical headroom fixture; no institutional comparison.

The service-5 technology is hypothetical and specified at initialization, not a
free upgrade acquired by any controller. This module does not run a holdout.
The named neutral planner retains feasible care when other activities are omitted.
"""
from collections import defaultdict
from copy import deepcopy
from dataclasses import asdict
from fractions import Fraction as F

from institutional_lab.circular_resources import (
    OPS, Equipment, Recipe, ResourceOrder, ResourcePlan, ResourceState,
    ResourceTechnology, quote_plan,
)
from institutional_lab.circular_recruitment import (
    CareAssignment, CircularRecruitmentWorld, GovernanceAssignment, SitePlan,
    TickPlan, exact_json,
)
from institutional_lab.recruitment_ecology import RecruitmentConfig


CONTROLLER_NAME = 'neutral_headroom_feasible_subsets_v1'


def technology(energy=4, service=5, recovery=F(1)):
    """Common exogenous recipe: four machines; service tokens cost 1/10 energy."""
    if type(service) is not int or service < 1:
        raise ValueError('service must be a positive integer')
    recipes = {op: Recipe(energy=0, labor=0, food=0, capacity=0) for op in OPS}
    recipes.update(
        recycle=Recipe(energy=1, labor=1, food=0, capacity=1),
        build=Recipe(energy=1, labor=1, food=2, capacity=1),
        retire=Recipe(energy=0, labor=0, food=0, capacity=1),
        operate=Recipe(energy=F(1, 10), labor=0, food=0, capacity=4 * service),
    )
    return ResourceTechnology(delivered_energy=energy, recycle_yield=recovery,
                              lifetime=4, service_per_equipment=service,
                              recipes=recipes)


def _fund_food(world, group, amount, private_left, bank_left):
    """Deterministic prepaid local donations/bank, never future-harvest credit.

    Returns a quote without modifying balances. Keep each person's ordinary meal
    reserve of two, prefer one sufficient donor, then bank, then split donors/bank.
    These exogenous common authorizations are not a modeled consent institution.
    """
    if type(amount) is not int or amount < 0:
        raise ValueError('integer nonnegative food bill required')
    if not amount:
        return ()
    si = world.groups[group]['society']
    donors = sorted(world.living(group=group),
                    key=lambda p: (-private_left[p.pid], p.pid))
    for p in donors:
        if private_left[p.pid] >= amount:
            return ((p.pid, amount),)
    if bank_left[si] >= amount:
        return ((None, amount),)
    remaining = amount
    sources = []
    for p in donors:
        paid = min(private_left[p.pid], remaining)
        if paid:
            sources.append((p.pid, paid))
            remaining -= paid
        if not remaining:
            return tuple(sources)
    paid = min(bank_left[si], remaining)
    if paid:
        sources.append((None, paid))
        remaining -= paid
    return None if remaining else tuple(sources)


def _reserve_food(world, group, sources, private_left, bank_left):
    for pid, amount in sources:
        if pid is None:
            bank_left[world.groups[group]['society']] -= amount
        else:
            private_left[pid] -= amount


def _costs(orders, tech):
    return {name: sum((o.quantity * getattr(tech.recipes[o.operation], name)
                       for o in orders), F(0)) for name in ('energy', 'labor', 'food')}


def _ceil(value):
    return (value.numerator + value.denominator - 1) // value.denominator


def neutral_headroom_controller(world):
    """Care -> funded overhead -> quoted full replacement/useful subsets.

    This is a common deterministic physical planner, not an institutional policy.
    It uses current public stock and cost information, no future/RNG information.
    Fixed bundle priority: recycle+build, build, recycle, collect, operate-only.
    Only due/expired equipment is collected. Service is capped by harvesters and
    energy left after a bundle's costs. Missing feasible overhead is logged, not
    silently counted as paid; care remains in the final atomic plan regardless.
    """
    params = world.headroom_parameters
    care, governance, sites, diagnostics = [], [], [], []
    private_left = {p.pid: max(0, p.food - 2) for p in world.living()}
    bank_left = {i: s['bank'] for i, s in enumerate(world.societies)}
    for gi in range(len(world.groups)):
        state, tech = world.resource_states[gi], world.technology
        eligible = {p.pid: p for p in world.living(group=gi, adult=True)
                    if world._eligible(p)}
        assignments, uncovered = defaultdict(list), []
        for child in sorted((p for p in world.living(group=gi)
                             if p.age < world.config.maturity), key=lambda p: p.pid):
            candidates = [pid for pid in child.parents if pid in eligible]
            if not candidates:
                uncovered.append(child.pid)
                continue
            pid = min(candidates, key=lambda pid: (len(assignments.get(pid, ())), pid))
            assignments[pid].append(child.pid)
        care.extend(CareAssignment(pid, tuple(kids)) for pid, kids in assignments.items())
        available = sorted((p for p in eligible.values() if p.pid not in assignments),
                           key=lambda p: (-p.age, p.pid))
        requested_workers = params['governance_workers']
        requested_food = params['governance_food']
        gov_workers, gov_sources = (), ()
        gov_reason = None
        if requested_workers:
            if len(available) < requested_workers:
                gov_reason = 'governance_labor_shortfall'
            else:
                sources = _fund_food(world, gi, requested_food, private_left, bank_left)
                if sources is None:
                    gov_reason = 'governance_food_shortfall'
                else:
                    gov_workers = tuple(p.pid for p in available[:requested_workers])
                    available = available[requested_workers:]
                    gov_sources = sources
                    governance.append(GovernanceAssignment(gi, gov_workers, requested_food, sources))
                    _reserve_food(world, gi, sources, private_left, bank_left)
        due = sorted((e for e in state.equipment if e.expires <= world.tick),
                     key=lambda e: (e.expires, e.id))
        collection = ([ResourceOrder('retire', equipment_id=due[0].id)]
                      if due and tech.recipes['retire'].capacity >= 1 else [])
        # Only restore the target four future machines; never build an excess fleet.
        build_needed = sum(e.expires > world.tick for e in state.equipment) < 4
        recycle_amount = min(state.scrap, tech.recipes['recycle'].capacity)
        attempts, selected, seen = [], None, set()
        for name, recycle, build in (
                ('full_replacement', True, True), ('build', False, True),
                ('recycle', True, False), ('collect', False, False),
                ('operate_only', False, False)):
            base = [] if name == 'operate_only' else list(collection)
            if recycle:
                if not recycle_amount:
                    attempts.append(dict(candidate=name, reason='stock:scrap'))
                    continue
                base.append(ResourceOrder('recycle', recycle_amount))
            if build:
                if not build_needed:
                    attempts.append(dict(candidate=name, reason='replacement_not_due'))
                    continue
                base.append(ResourceOrder('build'))
            costs = _costs(base, tech)
            shifts = _ceil(costs['labor'])
            if shifts > len(available):
                attempts.append(dict(candidate=name, reason='labor', required_shifts=shifts))
                continue
            if costs['food'].denominator != 1:
                attempts.append(dict(candidate=name, reason='fractional_food_bill'))
                continue
            workers = tuple(p.pid for p in available[:shifts])
            harvesters = len(available) - shifts
            serviceable = sorted((e for e in state.equipment if e.built < world.tick <= e.expires),
                                 key=lambda e: (e.expires, e.id))
            token_cap = min(len(serviceable) * tech.service_per_equipment,
                            int(tech.recipes['operate'].capacity),
                            harvesters * world.config.capital_limit)
            op_cost = tech.recipes['operate'].energy
            spare_energy = state.available_energy - costs['energy']
            if spare_energy < 0:
                attempts.append(dict(candidate=name, reason='energy'))
                continue
            if op_cost:
                token_cap = min(token_cap, int(spare_energy // op_cost))
            orders = list(base)
            remaining = token_cap
            for machine in serviceable:
                q = min(tech.service_per_equipment, remaining)
                if q:
                    orders.append(ResourceOrder('operate', q, equipment_id=machine.id))
                    remaining -= q
            key = tuple((o.operation, o.quantity, o.equipment_id) for o in orders)
            if key in seen:
                continue
            seen.add(key)
            if not orders:
                attempts.append(dict(candidate=name, reason='no_useful_orders'))
                continue
            resource_plan = ResourcePlan(tuple(orders))
            bill = int(costs['food'])
            quote = quote_plan(state, resource_plan, tech, available_labor=shifts, funded_food=bill)
            if not quote.accepted:
                attempts.append(dict(candidate=name, reason=quote.reason))
                continue
            sources = _fund_food(world, gi, bill, private_left, bank_left)
            if sources is None:
                attempts.append(dict(candidate=name, reason='preharvest_food_shortfall', food=bill))
                continue
            selected = SitePlan(gi, resource_plan, workers, sources)
            sites.append(selected)
            _reserve_food(world, gi, sources, private_left, bank_left)
            selected_diagnostic = dict(candidate=name, workers=list(workers),
                food_sources=list(sources), costs=exact_json(dict(energy=quote.energy,
                labor=quote.labor, food=quote.food)), paid_service=sum(quote.service.values()),
                harvesters_available=harvesters,
                operations=[dict(operation=o.operation, quantity=exact_json(o.quantity),
                                 equipment_id=o.equipment_id) for o in orders])
            break
        selected_ops = {o.operation for o in selected.resources.orders} if selected else set()
        diagnostics.append(dict(group=gi, eligible_adults=len(eligible),
            care={str(pid): kids for pid, kids in assignments.items()},
            uncovered_children=uncovered, governance_requested_workers=requested_workers,
            governance_requested_food=requested_food, governance=list(gov_workers),
            governance_food_sources=list(gov_sources), governance_omission=gov_reason,
            due_equipment=[e.id for e in due], replacement_needed=build_needed,
            unmet_replacement=build_needed and 'build' not in selected_ops,
            selected=selected_diagnostic if selected else None,
            omitted_actions=[name for name, needed in (('retire', bool(due)),
                ('recycle', bool(recycle_amount)), ('build', build_needed))
                if needed and name not in selected_ops], rejected_candidates=attempts))
    world.control_plans.append(dict(tick=world.tick, controller=CONTROLLER_NAME,
                                   sites=diagnostics))
    return TickPlan(sites=tuple(sites), care=tuple(care), governance=tuple(governance))


def make_world(seed=0, probability=1, energy=4, service=5,
               governance_workers=1, governance_food=2, recovery=F(1), horizon=480):
    """Initialize the common hypothetical scenario; no post-init stock top-ups.

    Initial ledger-conserving redistribution matches the audited v14 fixture:
    each site's 104 personal food units become 100 biomass and four bank food.
    """
    for name, value in (('governance_workers', governance_workers), ('governance_food', governance_food)):
        if type(value) is not int or value < 0:
            raise ValueError(name + ' must be a nonnegative integer')
    if not governance_workers and governance_food:
        raise ValueError('positive governance activity food requires a named worker')
    c = RecruitmentConfig(environment='abundant', horizon=horizon, groups_per_society=1,
        founders_per_group=24, group_capacity=24, initial_food=12, maturity=4, maximum_age=24,
        genetic_strength=0, genetic_mutation=0, cultural_mutation=0, reproductive_mutation=0,
        cultural_learning=0, institutional_learning=0, institutional_mutation=0,
        exit_probability=0, conflict_enabled=False, resistance_enabled=False, social_genetics_enabled=False,
        monitoring_cost=0, resource_planning_enabled=True, initial_minerals=0,
        harvest_reserve_fraction=.8, renewable_regrowth_fraction=.2, bond_maintenance_cost=0,
        bond_reserve_food=0, investment_endowment=0, care_budget_high=3,
        fertility_probability_low=probability, fertility_probability_high=probability,
        birth_interval_low=1, birth_interval_high=1)
    states = [ResourceState(refined=1, scrap=1, equipment=[
        Equipment(id=i, built=i-3, expires=i+1) for i in range(4)]) for _ in range(3)]
    w = CircularRecruitmentWorld(seed=seed, config=c, regimes=('resident_vote',)*3,
        technology=technology(energy, service, recovery), resource_states=states,
        resource_controller=neutral_headroom_controller, governance_enabled=True,
        initial_override={'culture':'C'}, reproductive_trait_override={
            'fertility':1, 'investment':1, 'status_choice':0, 'pair_capacity':0, 'stewardship':1})
    w.control_plans = []
    w.headroom_parameters = dict(controller=CONTROLLER_NAME,
        governance_workers=governance_workers, governance_food=governance_food,
        technology_status='exogenous_common_hypothetical_scenario_from_initialization',
        governance_effect='reserved_work_and_extra_food_only_no_detection_or_security_effect',
        governance_direct_energy=0, governance_direct_material=0)
    for gi in range(3):
        members = sorted(w.living(group=gi), key=lambda p: p.pid)
        for j, person in enumerate(members):
            person.age = j
        for j in range(4):
            members[j].parents = (members[8+2*j].pid, members[9+2*j].pid)
        remaining = 104
        for person in members:
            amount = min(person.food - 4, remaining)
            person.food -= amount
            remaining -= amount
        if remaining:
            raise RuntimeError('startup stock transfer infeasible')
        w.groups[gi]['biomass'] += 100
        w.societies[gi]['bank'] += 4
    w.check()
    initial = dict(people=[asdict(p) for p in w.people.values()], groups=deepcopy(w.groups),
        banks=[s['bank'] for s in w.societies], resources=[s.report() for s in w.resource_states],
        scenario=deepcopy(w.headroom_parameters))
    return w, initial
