"""Operational demographic screens and explicit resource-budget diagnostics.

These utilities do not alter a simulation engine, estimate human parameters or
certify a stationary population/ESS. Profiles and numerical thresholds were
declared before outcomes; an escrow-accounting correction retains the original
attempt and does not change any physical configuration or selection ranking.
"""


def _nonnegative_int(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(name + ' must be a nonnegative integer')
    return value


def food_demand(population, positive_harvest_actions, funded_bonds, births,
                bond_cost=1, reproduction_cost=4, other_outflows=0):
    """Food/biomass use for a fully fed period under declared action counts.

    A funded bond has two paying endpoints. Parental care and newborn endowments
    are transfers, not extra sinks; adding them here would double count food.
    Harvest effort is one unit for each strictly positive harvesting action.
    """
    values=locals()
    for name,value in values.items():_nonnegative_int(value,name)
    return 2*population+positive_harvest_actions+2*funded_bonds*bond_cost+births*reproduction_cost+other_outflows


def budget_margin(renewable_supply, population, positive_harvest_actions,
                  funded_bonds, births, bond_cost=1, reproduction_cost=4,
                  other_outflows=0, net_imports=0):
    """Supply minus declared fully-fed demand, excluding inventory drawdown.

    Negative does not prove extinction: numbers, actions, imports and nutrition
    can change. Group bounds require net imports because groups exchange food.
    """
    _nonnegative_int(renewable_supply,'renewable_supply')
    if type(net_imports) is not int:raise ValueError('net_imports must be an integer')
    return renewable_supply+net_imports-food_demand(population,positive_harvest_actions,
        funded_bonds,births,bond_cost,reproduction_cost,other_outflows)


def profiles():
    """Fixed selection order, unrelated to observed outcomes or regime ranking."""
    result=[]
    for layer in ('full','low_friction'):
        for bond in (1,0):
            for age in (12,24):
                overrides=dict(initial_minerals=0,bond_maintenance_cost=bond,maximum_age=age)
                if layer=='low_friction':
                    overrides.update(conflict_enabled=False,resistance_enabled=False,social_expression='off')
                result.append(dict(profile_id=f'{layer}_bond{bond}_age{age}',overrides=overrides))
    return result


def snapshot(world, adult_deaths_total=0):
    """Take a read-only snapshot; caller counts deaths of tick-start adults.

    Do not derive adult deaths from dead persons' final age: a juvenile can reach
    maturity age and die that tick without becoming a surviving adult.
    """
    _nonnegative_int(adult_deaths_total,'adult_deaths_total')
    from .multilevel import ECOLOGIES
    living=world.living();adults=world.living(adult=True)
    initial_biomass=ECOLOGIES[world.config.environment][0]
    return dict(tick=world.tick,population=len(living),adults=len(adults),
        matured=sum(s['matured'] for s in world.societies),adult_deaths=adult_deaths_total,
        biomass=[g['biomass'] for g in world.groups],
        group_populations=[len(world.living(group=i)) for i in range(len(world.groups))],
        growth=world.growth_total,harvest=sum(g['harvest'] for g in world.groups),
        group_growth=[g['biomass']+g['harvest']-initial_biomass for g in world.groups],
        group_harvest=[g['harvest'] for g in world.groups],
        group_societies=[g['society'] for g in world.groups],
        food_consumed=sum(s['food_consumed'] for s in world.societies),
        maintenance_need=sum(s['maintenance_need'] for s in world.societies),
        adequately_fed=sum(p.nutrition==2 for p in living),
        food_inventory=sum(s['bank'] for s in world.societies)+sum(p.food for p in living),
        total_food_inventory=world.inventory()-sum(g['biomass'] for g in world.groups),
        food_by_society=[s['bank']+sum(p.food for p in living if p.society==i) for i,s in enumerate(world.societies)],
        inventory=world.inventory(),founder_survivors=sum(not p.parents for p in living),
        site_populations=[len(world.living(society=i)) for i in range(3)],
        site_adults=[len(world.living(society=i,adult=True)) for i in range(3)],
        site_adult_roles=[{str(role):sum(world.reproductive_roles[p.pid]==role for p in adults if p.society==i)
                          for role in (0,1)} for i in range(3)])


def viability_gate(snapshots, config=None):
    """Fixed 12-tick demographic and 24-tick occupied-resource screen.

    Resource checks require biomass nondepletion over groups occupied at window
    end, available-food nondepletion over societies occupied at window end, and
    total-food nondepletion globally (including treaty escrow); the
    demographic check still permits 25% recent population loss. Neither this
    gate nor positive population establishes a stationary environment or ESS.
    """
    if not isinstance(snapshots,(list,tuple)) or not snapshots:raise ValueError('snapshots required')
    end=snapshots[-1]
    ticks=[r['tick'] for r in snapshots]
    if any(type(t) is not int or t<0 for t in ticks) or ticks!=sorted(set(ticks)):
        raise ValueError('snapshots require unique increasing nonnegative integer ticks')
    index={row['tick']:row for row in snapshots}
    if end['tick']-12 not in index or end['tick']-24 not in index:
        raise ValueError('twelve- and twenty-four-tick start snapshots required')
    start=index[end['tick']-12];resource_start=index[end['tick']-24]
    for row in (resource_start,start,end):
        for name in ('population','adults','matured','adult_deaths','growth','harvest'):
            _nonnegative_int(row[name],name)
        if row['adults']>row['population']:raise ValueError('adult count exceeds population')
        group_count=len(row['biomass'])
        for name in ('group_populations','group_growth','group_harvest'):
            if len(row[name])!=group_count:raise ValueError('group arrays differ')
        for name in ('biomass','group_populations','group_growth','group_harvest'):
            for value in row[name]:_nonnegative_int(value,name)
        if sum(row['group_populations'])!=row['population']:raise ValueError('group population census mismatch')
        if sum(row['group_growth'])!=row['growth'] or sum(row['group_harvest'])!=row['harvest']:
            raise ValueError('group resource census mismatch')
        _nonnegative_int(row['food_inventory'],'food_inventory')
        _nonnegative_int(row['total_food_inventory'],'total_food_inventory')
        if row['total_food_inventory']<row['food_inventory']:raise ValueError('available food exceeds total food')
        if len(row['food_by_society'])!=3 or len(row['site_populations'])!=3:raise ValueError('three society arrays required')
        for value in row['food_by_society']+row['site_populations']:_nonnegative_int(value,'society census')
        if sum(row['food_by_society'])!=row['food_inventory'] or sum(row['site_populations'])!=row['population']:
            raise ValueError('society food/population census mismatch')
    if len(start['biomass'])!=len(end['biomass']) or len(resource_start['biomass'])!=len(end['biomass']):
        raise ValueError('group count changed within window')
    recent_matured=end['matured']-start['matured'];recent_deaths=end['adult_deaths']-start['adult_deaths']
    recent_growth=end['growth']-start['growth'];recent_harvest=end['harvest']-start['harvest']
    for name,value in dict(recent_matured=recent_matured,recent_deaths=recent_deaths,
                           recent_growth=recent_growth,recent_harvest=recent_harvest).items():
        _nonnegative_int(value,name)
    occupied=[i for i,n in enumerate(end['group_populations']) if n>0]
    group_growth=[a-b for a,b in zip(end['group_growth'],resource_start['group_growth'])]
    group_harvest=[a-b for a,b in zip(end['group_harvest'],resource_start['group_harvest'])]
    for value in group_growth+group_harvest:_nonnegative_int(value,'recent group resource flow')
    occupied_growth=sum(group_growth[i] for i in occupied)
    occupied_harvest=sum(group_harvest[i] for i in occupied)
    occupied_sites=[i for i,n in enumerate(end['site_populations']) if n>0]
    food_changes=[a-b for a,b in zip(end['food_by_society'],resource_start['food_by_society'])]
    occupied_food_change=sum(food_changes[i] for i in occupied_sites)
    checks=dict(population_floor=end['population']>=12,adult_floor=end['adults']>=6,
        recent_maturation_positive=recent_matured>0,
        adult_replacement=recent_matured>=recent_deaths,
        population_retention=4*end['population']>=3*start['population'],
        occupied_group_stock=all(end['biomass'][i]>0 for i in occupied),
        occupied_resource_nondepletion=occupied_growth>=occupied_harvest,
        occupied_food_nondepletion=occupied_food_change>=0,
        global_total_food_nondepletion=end['total_food_inventory']>=resource_start['total_food_inventory'])
    return dict(passed=all(checks.values()),checks=checks,
        failure_reasons=[name for name,passed in checks.items() if not passed],
        metrics=dict(window_start=start['tick'],window_end=end['tick'],window_ticks=12,
            resource_window_start=resource_start['tick'],resource_window_ticks=24,
            population_start=start['population'],population_end=end['population'],adults_end=end['adults'],
            matured_recent=recent_matured,adult_deaths_recent=recent_deaths,
            growth_recent=recent_growth,harvest_recent=recent_harvest,
            growth_harvest_ratio=recent_growth/recent_harvest if recent_harvest else None,
            global_80_percent_coverage_descriptive=5*recent_growth>=4*recent_harvest,
            biomass_change=sum(end['biomass'])-sum(start['biomass']),
            inventory_change=end.get('inventory',0)-start.get('inventory',0),
            founder_survivors=end.get('founder_survivors'),site_adults=end.get('site_adults'),
            occupied_groups_at_end=occupied,occupied_societies_at_end=occupied_sites,
            food_change_by_society_24=food_changes,occupied_society_food_change_24=occupied_food_change,
            global_food_change_24=end['food_inventory']-resource_start['food_inventory'],
            global_total_food_change_24=end['total_food_inventory']-resource_start['total_food_inventory'],
            total_food_inventory_end=end['total_food_inventory'],
            unavailable_food_inventory_end=end['total_food_inventory']-end['food_inventory'],
            occupied_group_growth_recent=occupied_growth,occupied_group_harvest_recent=occupied_harvest,
            occupied_group_resource_balance=occupied_growth-occupied_harvest,
            food_consumed_recent=end.get('food_consumed',0)-start.get('food_consumed',0),
            maintenance_need_recent=end.get('maintenance_need',0)-start.get('maintenance_need',0),
            adequately_fed_end=end.get('adequately_fed'),
            food_inventory_change=end.get('food_inventory',0)-start.get('food_inventory',0)),
        interpretation='Operational recent replacement/viability screen only; not stationarity, ESS, or every-jurisdiction survival')


def select_profiles(rows):
    """Select first fixed-rank profile with >=3/4 discovery passes in any resident.

    Requires the complete predeclared 384-row discovery grid. Every pass rate and
    every failure remains available; selection does not rank governments.
    """
    if not isinstance(rows,(list,tuple)):raise ValueError('rows must be a sequence')
    environments=('abundant','constrained','scarce');residents=('00','01','10','11');seeds=(100,101,102,103)
    pids=[p['profile_id'] for p in profiles()]
    expected={(e,p,r,s) for e in environments for p in pids for r in residents for s in seeds}
    index={}
    for row in rows:
        key=(row['environment'],row['profile_id'],row['resident'],row['seed'])
        if key in index:raise ValueError('duplicate discovery cell')
        if type(row['gate']['passed']) is not bool:raise ValueError('gate passed must be bool')
        index[key]=row
    if set(index)!=expected:raise ValueError('complete predeclared discovery grid required')
    rates=[];selected={}
    for environment in environments:
        choice=None
        for profile_id in pids:
            counts={resident:sum(index[(environment,profile_id,resident,seed)]['gate']['passed'] for seed in seeds) for resident in residents}
            eligible=any(count>=3 for count in counts.values())
            rates.append(dict(environment=environment,profile_id=profile_id,passes_by_resident=counts,
                              seeds_per_resident=4,eligible=eligible))
            if choice is None and eligible:choice=profile_id
        selected[environment]=choice
    return dict(selected=selected,pass_rates=rates,
        selection_rule='first fixed-order profile with >=3/4 viable discovery seeds for at least one of four joint residents',
        no_pass_rule='None; do not silently select a failed profile or recycle held-out outcomes')
