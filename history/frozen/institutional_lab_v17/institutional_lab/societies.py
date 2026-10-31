"""Operational but deliberately small multigeneration institution experiment.

All labels select the same proposal menu under different explicit decision rules.
One world contains four sites; no regime receives a productivity or fertility bonus.
This is synthetic model evidence, not a calibrated political or demographic model.
"""
from copy import deepcopy
from dataclasses import asdict
import hashlib
import json
from random import Random

from .coupled import CoupledWorld
from .evolution import Allocation, DemographyConfig, Individual, Population
from .governance import Constituent, ExecutiveAuthority, Policy
from .kernel import Infeasible, Order, Stock, World

RULE_ORDER = ("shareholder", "resident_vote", "technocratic", "voluntary")


def _hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def initialize(seed=0, assignment=RULE_ORDER):
    if type(seed) is not int or len(assignment) != 4 or any(r not in RULE_ORDER for r in assignment):
        raise ValueError("integer seed and four supported rules required")
    sites, people, residence, holdings, authorities = {}, {}, {}, {}, {}
    for i, rule in enumerate(assignment):
        site = f"S{i}"
        # Site heterogeneity is identical across matched rule assignments.
        sites[site] = Stock(ore=120 + 10 * (i % 2), biomass=400 + 10*i,
                            capacity=800, food=12, labor=12, solar=12, solar_opportunity=24)
        holdings[site] = {}
        for j, age in enumerate((4, 5, 6, 7, 1, 2)):
            pid = f"{site}:founder:{j}"
            markers = tuple(Random(seed * 101 + j * 17 + b).randrange(2) for b in range(8))
            parents = (f"{site}:founder:0", f"{site}:founder:1") if j >= 4 else ()
            people[pid] = Individual(pid, age, markers, parents=parents)
            residence[pid] = site
            holdings[site][pid] = 6 if j == 0 else 4 if j == 1 else 0
        controller = f"{site}:founder:0"
        authorities[site] = ExecutiveAuthority(rule, controller, (site,), (), "care_first", 1)
    world = World(sites, ownership={s: "recorded shareholders" for s in sites},
                  control={s: a.controller for s, a in authorities.items()})
    cfg = DemographyConfig(maturity=4, gestation=2, maximum_age=24,
                            conception_probability=0.75, marker_mutation_probability=0.02)
    sim = CoupledWorld(world, Population(people, seed=seed, config=cfg), residence)
    return sim, authorities, holdings


def _living(sim, site, adults_only=False):
    return sorted(pid for pid, p in sim.population.individuals.items()
                  if p.alive and sim.residence[pid] == site
                  and (not adults_only or p.age >= sim.population.config.maturity))


def _franchise(sim, site, holdings):
    residents = set(_living(sim, site, True))
    owners = {pid for pid, shares in holdings[site].items()
              if shares and sim.population.individuals[pid].alive
              and sim.population.individuals[pid].age >= sim.population.config.maturity}
    return tuple(Constituent(pid, pid in residents, holdings[site].get(pid, 0))
                 for pid in sorted(residents | owners))


def _estate_transfer(sim, holdings):
    """Issuer-specific shares pass to adult children, else issuer-local adults.

    Children may live elsewhere. Vacant estates retain shares; no new shares.
    """
    events = []
    for site, ledger in holdings.items():
        before = sum(ledger.values())
        for pid in sorted(tuple(ledger)):
            if ledger[pid] == 0 or sim.population.individuals[pid].alive:
                continue
            adults = sorted(p for p, person in sim.population.individuals.items()
                            if person.alive and person.age >= sim.population.config.maturity)
            children = [p for p in adults if pid in sim.population.individuals[p].parents]
            eligible = children or _living(sim, site, True)
            if eligible:
                heir = eligible[0]
                amount = ledger[pid]
                ledger[heir] = ledger.get(heir, 0) + amount
                ledger[pid] = 0
                events.append({"issuer": site, "from": pid, "to": heir, "shares": amount})
        if sum(ledger.values()) != before:
            raise RuntimeError("estate shares not conserved")
    return events


def _plan(sim, site, name, holdings, governance_labor=1):
    stock = sim.world.sites[site]
    living = _living(sim, site)
    children = [p for p in living if sim.population.individuals[p].age < sim.population.config.maturity]
    # Common starvation rationing rotates ID order; no institutional priority.
    shift = sim.world.tick % max(len(living), 1)
    ration_order = living[shift:] + living[:shift]
    available_food = stock.food - stock.food // 20
    growth = stock.biomass * (stock.capacity - stock.biomass) // (10 * stock.capacity)
    work = max(0, stock.labor - governance_labor)
    harvest = min(max(0, len(living) - available_food), stock.biomass + growth, work, 20)
    work -= harvest
    # Every site reserves at most 20 energy; default solar supplies 24 each.
    energy = 20 - harvest
    care = min(len(children), work) if name == "care_first" else 0
    work -= care
    mine = min(stock.ore, work, energy, 4)
    work -= mine
    if name == "production_first":
        care = min(len(children), work)
    fed = set(ration_order[:min(len(living), available_food + harvest)])
    child_shift = sim.world.tick % max(len(children), 1)
    care_order = children[child_shift:] + children[:child_shift]
    cared = set(care_order[:care])
    # Material production and individual dividend claims are distinct records.
    owners = sorted(p for p, shares in holdings[site].items() if shares > 0 and sim.population.individuals[p].alive)
    total = sum(holdings[site][p] for p in owners)
    dividends = {p: mine * holdings[site][p] // total for p in owners} if total else {}
    remainder = mine - sum(dividends.values())
    for p in owners[:remainder]:
        dividends[p] += 1
    allocations = {p: Allocation(int(p in fed), int(p in cared), 0) for p in living}
    orders = (Order(site, "harvest", harvest), Order(site, "mine", mine))
    return {"policy": Policy(name, orders), "allocations": allocations,
            "dividends": dividends, "mine": mine, "food": len(fed), "care": len(cared), "unallocated_material": mine if not owners else 0}


def _utilities(sim, plans, constituents, material_weight=2):
    utilities = {}
    for c in constituents:
        children = [p for p, person in sim.population.individuals.items() if person.alive and c.identifier in person.parents]
        row = {}
        for name, plan in plans.items():
            own = plan["allocations"].get(c.identifier, Allocation())
            family_care = sum(plan["allocations"].get(p, Allocation()).care for p in children)
            row[name] = 4 * own.food + 3 * own.care + family_care + material_weight * plan["dividends"].get(c.identifier, 0)
        utilities[c.identifier] = row
    return utilities


def _replace_vacancy(sim, site, authority, holdings):
    live = _living(sim, site, True)
    if authority.controller in live or not live:
        return None
    authority.constituents = _franchise(sim, site, holdings)
    members = [c.identifier for c in authority.constituents if (c.shares > 0 if authority.rule == "shareholder" else c.resident)]
    if not members:
        return None
    # Seniority is an explicit common candidate-score assumption, not competence.
    scores = {p: sim.population.individuals[p].age for p in live}
    utilities = {c.identifier: scores for c in authority.constituents}
    old = authority.controller
    decision = authority.replace_executive(members[0], sim.population, sim.world, live,
                    utilities, objective=scores, default_candidate=live[0])
    return {"previous": old, "successor": authority.controller, "rule": authority.rule,
            "decision": asdict(decision), "selection_assumption": "common reported seniority preference"}


def experiment(seed=0, horizon=60, assignment=RULE_ORDER, *, migration=False,
               mutation_probability=0.0, material_weight=2):
    if type(horizon) is not int or horizon < 1 or horizon > 500:
        raise ValueError("horizon must be an integer in 1..500")
    if not 0 <= mutation_probability <= 1:
        raise ValueError("mutation_probability must be in [0,1]")
    if type(material_weight) is not int or material_weight < 0:
        raise ValueError("material_weight must be a nonnegative integer")
    sim, authorities, holdings = initialize(seed, assignment)
    initial = {"stocks": {s: asdict(v) for s, v in sim.world.sites.items()},
               "individuals": {p: asdict(v) for p, v in sim.population.individuals.items()},
               "residence": deepcopy(sim.residence), "holdings": deepcopy(holdings)}
    initial_hash = _hash(initial)
    institutional = {s: {"initial_rule": authorities[s].rule, "rule": authorities[s].rule,
                         "persistence_ticks": 0, "successions": 0, "replications": 0,
                         "mutations": 0, "extinction_tick": None} for s in authorities}
    trace = []
    rejected = 0
    for tick in range(horizon):
        work, auth, claims = deepcopy(sim), deepcopy(authorities), deepcopy(holdings)
        estates = _estate_transfer(work, claims)
        decisions, orders, allocations, successions = {}, [], {}, []
        dividends = {}
        failure = None
        # Refresh all physical budgets and legal control before approving any order.
        for site in sorted(work.world.sites):
            work.world.sites[site].labor = len(_living(work, site, True)) * 3
            auth[site].constituents = _franchise(work, site, claims)
            succession = _replace_vacancy(work, site, auth[site], claims)
            if succession:
                succession["site"] = site
                successions.append(succession)
        for site in sorted(work.world.sites):
            adults = _living(work, site, True)
            authority = auth[site]
            if authority.controller not in adults:
                # A vacancy cannot authorize new production; existing food can feed
                # residents without claiming a functioning constitutional decision.
                stock = work.world.sites[site]
                available = stock.food - stock.food // 20
                allocations.update({pid: Allocation(int(i < available), 0)
                                    for i, pid in enumerate(_living(work, site))})
                continue
            plans = {n: _plan(work, site, n, claims) for n in ("care_first", "production_first")}
            utility = _utilities(work, plans, authority.constituents, material_weight)
            objective = {n: 4*p["food"] + 3*p["care"] + p["mine"] for n, p in plans.items()}
            decision = authority.submit(authority.controller, work.population,
                            [p["policy"] for p in plans.values()], utility, world=work.world, objective=objective)
            orders.extend(authority.approved_orders(authority.controller, work.population, work.world, decision))
            allocations.update(plans[decision.selected_policy]["allocations"])
            for pid, amount in plans[decision.selected_policy]["dividends"].items():
                dividends[pid] = dividends.get(pid, 0) + amount
            decisions[site] = decision
        allocations = {pid: Allocation(a.food, a.care, dividends.get(pid, 0))
                       for pid, a in allocations.items()}
        requests = []
        if tick % 3 == 0:
            for site in sorted(work.world.sites):
                adults = _living(work, site, True)
                if len(adults) >= 2:
                    # Every eligible adult may be a gestator; only one common pair
                    # is requested per site per three ticks, independent of regime.
                    rotate = (tick // 3) % len(adults)
                    rotated = adults[rotate:] + adults[:rotate]
                    requests.append((rotated[0], rotated[1]))
        try:
            moved = []
            if migration:
                from .mobility import Migration, migrate_and_step, voluntary_destination
                # Optional state-dependent move; no authority to move a real person.
                offers = {}
                for s in work.world.sites:
                    living = len(_living(work, s))
                    offers[s] = (work.world.sites[s].food // max(1, living), 1)
                moves = []
                if tick % 8 == 7:
                    for site in sorted(work.world.sites):
                        eligible = [p for p in _living(work, site, True) if p != auth[site].controller]
                        reserve = sum(a.food for p, a in allocations.items() if work.residence[p] == site)
                        stock = work.world.sites[site]
                        if eligible and stock.food - stock.food // 20 > reserve + 2 and stock.labor > 12:
                            destination = voluntary_destination(offers[site][0], {s: v for s,v in offers.items() if s != site})
                            if destination:
                                moves.append(Migration(eligible[0], destination, food=1, food_cost=1, labor_cost=1))
                                break
                result = migrate_and_step(work, moves, orders, allocations, tuple(requests))
                moved = result.get("migration", {}).get("moves", [])
            else:
                result = work.step(orders, allocations, tuple(requests))
            for site, decision in decisions.items():
                auth[site].acknowledge(decision)
        except (Infeasible, ValueError) as exc:
            # Record every failed batch; rejected worlds are not dropped. A common
            # no-production/no-allocation fallback advances biological time once.
            rejected += 1
            result = sim.step([], {})
            failure = str(exc)
            decisions, successions, estates, moved = {}, [], [], []
        else:
            sim, authorities, holdings = work, auth, claims
        for change in successions:
            site = change["site"]
            institutional[site]["successions"] += 1
            institutional[site]["replications"] += 1
            # Exogenous mutation stress test, not evolutionary selection.
            rng = Random(seed * 1000003 + tick * 101 + int(site[1:]))
            if rng.random() < mutation_probability:
                old = authorities[site].rule
                authorities[site].rule = rng.choice([r for r in RULE_ORDER if r != old])
                institutional[site]["mutations"] += 1
                change["inherited_rule"] = authorities[site].rule
        site_rows = {}
        for site, authority in authorities.items():
            alive = _living(sim, site)
            institution = institutional[site]
            institution["rule"] = authority.rule
            if alive:
                institution["persistence_ticks"] += 1
            elif institution["extinction_tick"] is None:
                institution["extinction_tick"] = tick + 1
            site_rows[site] = {"rule": authority.rule, "living": len(alive),
                "adults": len(_living(sim, site, True)), "food": sim.world.sites[site].food,
                "biomass": sim.world.sites[site].biomass, "material": sim.world.sites[site].material,
                "controller": authority.controller, "decision": asdict(decisions[site]) if site in decisions else None}
        trace.append({"tick": tick + 1, "rejected": failure is not None, "reason": failure,
                      "fallback": "no production or allocation" if failure else None, "sites": site_rows,
                      "successions": successions, "estates": estates, "migration": moved,
                      "accounting": result["physical"], "births": sim.population.births,
                      "deaths": sim.population.deaths})
    sim.validate()
    final = sim.population.metrics()
    depths = {}
    def depth(pid):
        if pid not in depths:
            parents = sim.population.individuals[pid].parents
            depths[pid] = 1 + max((depth(p) for p in parents), default=-1)
        return depths[pid]
    final["maximum_pedigree_depth"] = max(depth(p) for p in sim.population.individuals)
    final["parent_offspring_maturation_events"] = sum(p.offspring_matured for p in sim.population.individuals.values())
    final["institutions"] = institutional
    final["sites"] = {s: {"stocks": asdict(v), "living": len(_living(sim,s))} for s,v in sim.world.sites.items()}
    final["lineage"] = {pid: {"parents": list(p.parents), "age": p.age,
                               "alive": p.alive, "pedigree_depth": depths[pid],
                               "residence": sim.residence[pid]}
                        for pid, p in sim.population.individuals.items()}
    final["holdings"] = holdings
    final["world_tick"] = sim.world.tick
    final["franchise"] = {s: [asdict(c) for c in _franchise(sim, s, holdings)] for s in authorities}
    return {"schema": "institutional-lab/multigeneration/v1", "seed": seed,
            "horizon": horizon, "assignment": list(assignment), "initial_physical_population_sha256": initial_hash,
            "material_utility_weight": material_weight, "migration_enabled": migration, "institution_mutation_probability": mutation_probability,
            "rejected_batches": rejected, "final": final, "trace": trace,
            "invariants": sim.world.check(),
            "interpretation": "Uncalibrated synthetic finite-menu constitutional experiment; not empirical or causal evidence",
            "rng_limit": "Initial states and seeds are paired; changed birth/death paths change shared demographic RNG consumption. No pathwise common-random-number guarantee."}


def matched_experiments(seeds=range(3), horizon=60, *, migration=False, material_weight=2):
    seeds = tuple(seeds)
    if not seeds or any(type(s) is not int for s in seeds):
        raise ValueError("nonempty integer seeds required")
    runs = []
    for seed in seeds:
        for shift in range(4):
            assignment = RULE_ORDER[shift:] + RULE_ORDER[:shift]
            runs.append(experiment(seed, horizon, assignment, migration=migration, material_weight=material_weight))
    return {"schema": "institutional-lab/paired-worlds/v1", "runs": runs,
            "design": "Four cyclic rule assignments counterbalance fixed site endowments; all populations, pedigrees, neutral markers and resources start identical within seed.",
            "limitations": "Synthetic uncalibrated outcomes. Cyclic assignment is not randomization over all permutations; demographic RNG drifts after divergent events. No significance or causal claim."}


# Public orchestration API aliases.
run_experiment = experiment
paired_experiments = matched_experiments
