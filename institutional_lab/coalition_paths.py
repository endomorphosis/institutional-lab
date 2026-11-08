"""Finite full-world paths of conditional pure Nash choices, NOT a world SPE.

Replay starts from an isolated copy of a supplied world, including its RNG state.
Only configured coalition decisions branch. All other mechanisms retain their
ordinary rules. A fixed roster may die, migrate, become incumbent or run out of
food; this module never recruits a replacement. No probability measure is added.
"""
from copy import deepcopy
from dataclasses import asdict
from fractions import Fraction
import hashlib
import json

from .coalition_enforcement_game import terminal_outcome

MAX_TICKS = 32
MAX_REPLAYS = 10000
MAX_PATHS = 1000
SCOPE = ('Finite-horizon full-world trajectories of myopic conditional pure Nash '
         'choices with a fixed configured roster and initial RNG state; not '
         'finite-horizon/world SPE, probabilities, empirical forecasts or ESS.')


class ExplorationLimitError(RuntimeError):
    """No result is returned: the requested tree was not fully explored."""


class ReplayMismatchError(ValueError):
    """A witness is missing, stale, invalid, or unused by this replay."""


class _Frontier(Exception):
    def __init__(self, witness):
        self.witness = witness


def _json_exact(value):
    if isinstance(value, Fraction):
        return str(value)
    raise TypeError(f'not JSON serializable: {type(value).__name__}')


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), default=_json_exact)


def _validate(world, ticks):
    from .integrated_society import IntegratedSocietyWorld, integrated_controller
    # Python deepcopy shares functions/closures, which can mutate the original
    # world or external state. Only the built-in deterministic runtime is covered.
    if type(world) is not IntegratedSocietyWorld:
        raise ValueError('replay requires an unmodified IntegratedSocietyWorld, not a subclass')
    if (world.resource_controller is not integrated_controller or
            world._physical_controller not in (None, integrated_controller) or
            any(callable(value) for name, value in vars(world).items()
                if name not in ('resource_controller', '_physical_controller'))):
        raise ValueError('custom controllers and instance callbacks are not supported by isolated replay')
    if type(ticks) is not int or not 0 <= ticks <= MAX_TICKS:
        raise ValueError(f'ticks must be an integer in [0, {MAX_TICKS}]')
    if not world.config.endogenous_enforcement or not getattr(world, 'coalition_enforcement_scenarios', {}):
        raise ValueError('at least one configured security coalition is required')
    if getattr(world, '_integrated_in_step', False) or hasattr(world, '_coalition_profile_selector'):
        raise ValueError('supply an ordinary world at a completed tick boundary')
    world.check()


def _snapshot(world):
    inventory = world.inventory()
    conserved = inventory + sum(world.outflows.values()) == world.initial_inventory + world.growth_total
    if not conserved:
        raise RuntimeError('branch resource conservation failed')
    return dict(tick=world.tick, controllers=list(world.executives),
                inventory=inventory, growth_total=world.growth_total,
                initial_inventory=world.initial_inventory, outflows=dict(world.outflows),
                accounts=deepcopy(world._accounts()), conservation=conserved)


def _run(base, ticks, choices):
    # Frozen ResourceTechnology contains an unpicklable mappingproxy. Sharing
    # this immutable value is safe; all mutable state, including RNG, is copied.
    world = deepcopy(base, {id(base.technology): base.technology})
    witnesses = []
    rows = [_snapshot(world)]
    event_start = len(world.mechanism_events)
    journal_start = len(world.adapter_ledger.events)
    scenarios = deepcopy(world.coalition_enforcement_scenarios)

    def select(group, incumbent, successor, game, history, options):
        context = dict(tick=world.tick, group=group, incumbent=incumbent,
                       successor=successor, history=history, game=asdict(game))
        context = json.loads(_canonical(context))
        witness = dict(**context, context_sha256=hashlib.sha256(_canonical(context).encode()).hexdigest(),
                       equilibria=[list(p) for p in options])
        index = len(witnesses)
        if index == len(choices):
            raise _Frontier(witness)
        choice = choices[index]
        if not isinstance(choice, dict) or set(choice) != {'context_sha256', 'profile'}:
            raise ReplayMismatchError('choice requires exactly context_sha256 and profile')
        if choice['context_sha256'] != witness['context_sha256']:
            raise ReplayMismatchError('decision context differs from replay witness')
        profile = choice['profile']
        if not isinstance(profile, (list, tuple)) or tuple(profile) not in options:
            raise ReplayMismatchError('profile is not a current pure continuation equilibrium')
        profile = tuple(profile)
        from .strategic_defense_bridge_game import DefenseCoalitionGame, terminal_outcome as defense_outcome
        resolve = defense_outcome if isinstance(game, DefenseCoalitionGame) else terminal_outcome
        outcome = json.loads(_canonical(asdict(resolve(game, history, profile))))
        witnesses.append(dict(witness, selected=list(profile), outcome=outcome))
        return profile

    world._coalition_profile_selector = select
    frontier = None
    try:
        for _ in range(ticks):
            world.step()
            world.check()
            if world.coalition_enforcement_scenarios != scenarios:
                raise ReplayMismatchError('configured coalition roster/scenario changed during replay')
            rows.append(_snapshot(world))
    except _Frontier as stop:
        frontier = stop.witness
    finally:
        del world._coalition_profile_selector
    if len(witnesses) != len(choices):
        raise ReplayMismatchError('unused replay choices')
    status = ('completed' if frontier is None else
              'unresolved_no_pure_equilibrium' if not frontier['equilibria'] else 'branch_required')
    # An interrupted tick is not a valid final world state. Its executed prefix
    # is diagnostic evidence only, never a completed tick or terminal outcome.
    return dict(status=status, start_tick=base.tick, requested_ticks=ticks,
                completed_ticks=len(rows)-1, choices=deepcopy(list(choices)),
                witnesses=witnesses, rows=rows, frontier=frontier,
                events=deepcopy(world.mechanism_events[event_start:]),
                journal=deepcopy(world.adapter_ledger.events[journal_start:]),
                partial_tick=status != 'completed',
                final_report=deepcopy(world.report()) if status == 'completed' else None,
                scope=SCOPE)


def replay_equilibrium_path(world, ticks, choices):
    """Replay explicit context-bound choices; reject missing/extra/stale choices.

    An empty pure set terminates as unresolved, with no fabricated action and no
    final report. Only rows through the last complete tick have valid snapshots.
    """
    _validate(world, ticks)
    result = _run(world, ticks, deepcopy(list(choices)))
    if result['status'] == 'branch_required':
        raise ReplayMismatchError('missing explicit equilibrium choice')
    return result


def enumerate_equilibrium_paths(world, ticks, *, max_replays=1000, max_paths=100):
    """Exhaust all reachable conditional pure profiles, or raise on any cap.

    Counts concern paths, not unique terminal states: distinct supporter sets
    remain distinct even when they install the same ruler. No sampling, pruning,
    state merging, probabilities or bounds from incomplete trees are returned.
    Unresolved no-pure frontiers are separate from completed horizon paths.
    """
    _validate(world, ticks)
    for name, value, ceiling in (('max_replays', max_replays, MAX_REPLAYS),
                                 ('max_paths', max_paths, MAX_PATHS)):
        if type(value) is not int or not 1 <= value <= ceiling:
            raise ValueError(f'{name} must be an integer in [1, {ceiling}]')
    pending = [[]]
    paths, unresolved = [], []
    replay_count = 0
    while pending:
        if replay_count >= max_replays:
            raise ExplorationLimitError('replay cap reached; no exhaustive result available')
        choices = pending.pop()
        result = _run(world, ticks, choices)
        replay_count += 1
        if result['status'] == 'branch_required':
            frontier = result['frontier']
            children = [choices + [dict(context_sha256=frontier['context_sha256'], profile=p)]
                        for p in frontier['equilibria']]
            if replay_count + len(pending) + len(children) > max_replays:
                raise ExplorationLimitError('replay cap cannot cover frontier; no result available')
            pending.extend(reversed(children))
        else:
            (paths if result['status'] == 'completed' else unresolved).append(result)
            if len(paths) + len(unresolved) > max_paths:
                raise ExplorationLimitError('path cap reached; no exhaustive result available')
    return dict(status='exhaustive' if not unresolved else 'exhaustive_with_unresolved_frontiers',
                horizon_complete=not unresolved, start_tick=world.tick, ticks=ticks,
                paths=paths, unresolved=unresolved, replay_count=replay_count,
                limits=dict(max_replays=max_replays, max_paths=max_paths, max_ticks=MAX_TICKS),
                scenarios=deepcopy(world.coalition_enforcement_scenarios), scope=SCOPE)
