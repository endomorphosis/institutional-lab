"""Tick-zero common v17 neutral setup; no branch runner or political labels."""
from copy import deepcopy
from dataclasses import asdict, replace
from institutional_lab.institutional_mechanisms import InstitutionalMechanismWorld, MechanismConfig
from institutional_lab.circular_recruitment import exact_json
from validation.v16_headroom.common_fixture import make_world as headroom_world


def make_world(seed=0, probability=1, *, ceiling=72, exit_enabled=False,
               rebates=(0,0,0), audit_effective=True, horizon=24, movement_fee_per_adult=1, world_class=InstitutionalMechanismWorld):
    base,_=headroom_world(seed=seed,probability=probability,horizon=horizon)
    # Additional seats are admission capacity only: no food/people/equipment added.
    base.config=replace(base.config,group_capacity=26,partnership_limit=1)
    config=MechanismConfig(global_birth_ceiling=ceiling,exit_enabled=exit_enabled,
        rebates=tuple(rebates),audit_effective=audit_effective,
        movement_fee_per_adult=movement_fee_per_adult)
    world=world_class.from_initialized_circular(base,config)
    initial=dict(config=asdict(world.config),mechanisms=asdict(config),
        people=[asdict(p) for p in world.people.values()],groups=deepcopy(world.groups),
        banks=[s['bank'] for s in world.societies],resources=[s.report() for s in world.resource_states],
        claims=world.claim_report(),physical_inventory=world.inventory())
    return world,exact_json(initial)
