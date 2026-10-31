"""Reproducible exploratory runs of the opt-in integrated engine.

These are development/exploration outputs, not a held-out assay, empirical
calibration or an evolutionary-stability certificate.
"""
from dataclasses import asdict
from copy import deepcopy
from .integrated_society import IntegratedConfig, IntegratedSocietyWorld
from .multilevel import REGIMES


def run_integrated(seed=0, ticks=12, config_overrides=None, regimes=REGIMES, actions=None):
    if type(seed) is not int or type(ticks) is not int or ticks < 1:
        raise ValueError('integer seed and positive integer ticks required')
    if config_overrides is None:
        config_overrides = {}
    if type(config_overrides) is not dict:
        raise ValueError('configuration must be a JSON object')
    settings = dict(config_overrides)
    if "horizon" in settings and (type(settings["horizon"]) is not int or settings["horizon"] != ticks):
        raise ValueError("configuration horizon must equal requested ticks")
    settings["horizon"] = ticks
    config = IntegratedConfig(**settings)
    if len(regimes) != 3 or any(r not in REGIMES for r in regimes):
        raise ValueError('three supported initial institutional rules required')
    world = IntegratedSocietyWorld(seed=seed, config=config, regimes=tuple(regimes))
    if actions is not None:
        world.set_actions(actions)
    announced_actions = deepcopy(world.mechanism_actions)
    initial = dict(population=len(world.living()), inventory=world.inventory())
    checkpoints = []
    for _ in range(ticks):
        world.step()
        world.check()
        checkpoints.append(dict(tick=world.tick, population=len(world.living()),
                                inventory=world.inventory(),
                                regimes=[s['regime'] for s in world.societies]))
    return dict(schema='institutional-lab/integrated-exploration/v1', seed=seed,
                ticks_requested=ticks, ticks_completed=world.tick,
                configuration=asdict(config), initial_regimes=list(regimes),
                announced_actions=announced_actions,
                action_scope="Static announcement; diversion stays bound to its announcing actor, not successors",
                initial=initial, checkpoints=checkpoints, report=world.report(),
                evidence_scope='Synthetic exploratory run; not independent heldout evidence, empirical human calibration, or ESS proof')
