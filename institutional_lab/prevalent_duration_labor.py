"""Exact propagation from a stipulated mix of elapsed state-spell ages.

This is an opt-in model, not an estimator of prevalent spell lengths. Age one
means the current period is the first consecutive period in the initial state.
"""
from fractions import Fraction as F

from .cohort_share_forecast import _distribution
from .empirical_exit_game import _jsonable
from .shared_exit_game import _exact


def _prevalent_inputs(initial_state, initial_age_weights, age_matrices, horizon):
    """Validate and detach shared bounded duration-model inputs."""
    if type(initial_state) is not str or initial_state not in ('E', 'U', 'N'):
        raise ValueError('initial state E/U/N required')
    if type(horizon) is not int or not 0 <= horizon <= 12:
        raise ValueError('integer horizon 0..12 required')
    if type(initial_age_weights) not in (tuple, list) or not 1 <= len(initial_age_weights) <= 12:
        raise ValueError('one to twelve initial age weights required')
    weights = tuple(_exact(w, 'initial age weight', 128) for w in initial_age_weights)
    if min(weights) < 0 or sum(weights) != 1:
        raise ValueError('nonnegative normalized initial age weights required')
    # Trailing zero weights do not require matrices for unreachable ages.
    max_age = max(i + 1 for i, w in enumerate(weights) if w)
    needed = max_age + max(horizon - 1, 0) if horizon else 0
    if type(age_matrices) not in (tuple, list) or not needed <= len(age_matrices) <= 23:
        raise ValueError('insufficient or too many age-specific matrices')
    matrices = []
    for matrix in age_matrices:
        if type(matrix) not in (tuple, list) or len(matrix) != 3:
            raise ValueError('three rows per matrix required')
        matrices.append(tuple(_distribution(row) for row in matrix))
    origin = 'EUN'.index(initial_state)
    return origin, weights, tuple(matrices)


def prevalent_duration_labor(initial_state, initial_age_weights, age_matrices, horizon):
    """Propagate a single initial state with an explicit distribution of ages.

    The weight at zero-based index k is the mass at age k+1. Matrices are indexed
    by the source age before transition; a stay increments age, a move resets
    it to one. Up to twelve initial ages and twelve transitions are supported.
    """
    origin, weights, matrices = _prevalent_inputs(
        initial_state, initial_age_weights, age_matrices, horizon)
    mass = {(origin, i + 1): w for i, w in enumerate(weights) if w}
    # Separate absorbing no-first-exit mass from endpoint mass, which may return.
    survivor = {i + 1: w for i, w in enumerate(weights) if w}
    occupancy = [F(0)] * 3
    first_exit_history = []
    cumulative_first_exit = [F(0)] * 3
    # Fixed initial-age labels, not the changing age composition of survivors.
    initial_age_cumulative_exits = [[F(0)] * 3 for _ in weights]
    # Keep the first destination fixed while current state and age can change.
    # This is distinct from the absorbing survivor mass and the unlabelled mass.
    exited_mass = {}
    # First-destination spells which have never left that destination.
    destination_survivor = {}
    first_exit_cohorts = []
    cohort_cumulative_exits = []
    # Once a first-destination spell ends, its exit is recorded exactly once.
    cumulative_destination_spell_exits = [[F(0)] * 3 for _ in range(3)]
    history = []
    for t in range(1, horizon + 1):
        for (state, age), value in mass.items():
            occupancy[state] = _exact(occupancy[state] + value, 'occupancy', 12000)
        next_mass = {}
        for (state, age), value in mass.items():
            for destination, probability in enumerate(matrices[age - 1][state]):
                key = (destination, age + 1 if destination == state else 1)
                next_mass[key] = _exact(next_mass.get(key, F(0)) + value * probability, 'duration mass', 12000)
        mass = {key: value for key, value in next_mass.items() if value}
        # First exits are transitions from the still-uninterrupted initial spell,
        # not transitions from all endpoint mass (which can include returns).
        at_risk = _exact(sum(survivor.values(), F(0)), 'first exit risk mass', 12000)
        first_exit = [F(0)] * 3
        for age, value in survivor.items():
            for destination, probability in enumerate(matrices[age - 1][origin]):
                if destination != origin:
                    first_exit[destination] = _exact(first_exit[destination] + value * probability,
                                                     'first exit mass', 12000)
        # Undefined once nobody remains in the initial spell. Endpoint mass can
        # include returners and is not the risk set for a first exit.
        conditional_hazards = ([_exact(x / at_risk, 'first exit hazard', 12000)
                                for x in first_exit] if at_risk else None)
        cumulative_first_exit = [_exact(a + b, 'cumulative first exit mass', 12000)
                                 for a, b in zip(cumulative_first_exit, first_exit)]
        initial_age_groups = []
        for initial_age, initial_mass in enumerate(weights, 1):
            # Before its first exit, a group has only one possible current age.
            # Zero groups stay visible without looking up unreachable matrices.
            age = initial_age + t - 1
            risk = survivor.get(age, F(0))
            exits = ([_exact(risk * probability, 'initial age first exit mass', 12000)
                      if destination != origin else F(0)
                      for destination, probability in enumerate(matrices[age - 1][origin])]
                     if risk else [F(0)] * 3)
            cumulative = [_exact(old + new, 'initial age cumulative first exit mass', 12000)
                          for old, new in zip(initial_age_cumulative_exits[initial_age - 1], exits)]
            initial_age_cumulative_exits[initial_age - 1] = cumulative
            uninterrupted = _exact(risk - sum(exits), 'initial age survivor mass', 12000)
            hazards = ([_exact(value / risk, 'initial age first exit hazard', 12000)
                        for value in exits] if risk else None)
            incidence = ([_exact(value / initial_mass, 'initial age cumulative incidence', 12000)
                          for value in cumulative] if initial_mass else None)
            conditional_survival = (_exact(uninterrupted / initial_mass,
                                           'initial age conditional survival', 12000)
                                    if initial_mass else None)
            initial_age_groups.append(dict(initial_age=initial_age, initial_mass=initial_mass,
                                           pre_transition_risk_mass=risk,
                                           destination_mass=exits,
                                           conditional_destination_hazards=hazards,
                                           cumulative_destination_mass=cumulative,
                                           conditional_cumulative_exit_incidence=incidence,
                                           uninterrupted_mass=uninterrupted,
                                           conditional_survival=conditional_survival))
        # Track the first destination spell separately: returning later does not
        # restore a spell that has ended. Ages here start at one upon exit.
        next_destination_survivor = {}
        destination_spell_risk = [F(0)] * 3
        destination_spell_exits = [[F(0)] * 3 for _ in range(3)]
        cohort_risk = [[F(0)] * 3 for _ in first_exit_cohorts]
        cohort_exits = [[[F(0)] * 3 for _ in range(3)] for _ in first_exit_cohorts]
        for (destination, age), value in destination_survivor.items():
            # At the start of step t, a survivor of age a entered at t-a.
            cohort_index = t - age - 1
            cohort_risk[cohort_index][destination] = value
            destination_spell_risk[destination] = _exact(
                destination_spell_risk[destination] + value, 'destination spell risk', 12000)
            for next_state, probability in enumerate(matrices[age - 1][destination]):
                if next_state != destination:
                    exit_mass = _exact(value * probability, 'cohort destination spell exit', 12000)
                    cohort_exits[cohort_index][destination][next_state] = exit_mass
                    destination_spell_exits[destination][next_state] = _exact(
                        destination_spell_exits[destination][next_state] + exit_mass,
                        'destination spell exit', 12000)
            survived = _exact(value * matrices[age - 1][destination][destination],
                              'first destination spell survival', 12000)
            if survived:
                next_destination_survivor[(destination, age + 1)] = survived
        for destination, value in enumerate(first_exit):
            if value:
                next_destination_survivor[(destination, 1)] = value
        destination_survivor = next_destination_survivor
        destination_spell_hazards = [
            ([_exact(value / risk, 'destination spell exit hazard', 12000) for value in row]
             if risk else None)
            for row, risk in zip(destination_spell_exits, destination_spell_risk)]
        cumulative_destination_spell_exits = [
            [_exact(old + new, 'cumulative destination spell exit', 12000)
             for old, new in zip(old_row, new_row)]
            for old_row, new_row in zip(cumulative_destination_spell_exits, destination_spell_exits)]
        first_exit_cohorts.append(first_exit)
        # Entrants this step have not yet faced a destination-spell transition.
        cohort_risk.append([F(0)] * 3)
        cohort_exits.append([[F(0)] * 3 for _ in range(3)])
        cohort_cumulative_exits.append([[F(0)] * 3 for _ in range(3)])
        cohort_cumulative_exits = [
            [[_exact(old + new, 'cohort cumulative destination exit', 12000)
              for old, new in zip(old_row, new_row)]
             for old_row, new_row in zip(old_table, new_table)]
            for old_table, new_table in zip(cohort_cumulative_exits, cohort_exits)]
        # Age uniquely identifies the first-exit step for uninterrupted spells.
        # Keep zero-entry cohorts to make conditioning explicit at every step.
        spell_cohorts = []
        for entry_step, entrants in enumerate(first_exit_cohorts, 1):
            spell_age = t - entry_step + 1
            surviving = [destination_survivor.get((d, spell_age), F(0))
                         for d in range(3)]
            conditional = [_exact(value / total, 'cohort spell survival', 12000)
                           if total else None
                           for value, total in zip(surviving, entrants)]
            risk = cohort_risk[entry_step - 1]
            exits = cohort_exits[entry_step - 1]
            cumulative_exits = cohort_cumulative_exits[entry_step - 1]
            hazards = [([_exact(value / total, 'cohort destination exit hazard', 12000)
                         for value in row] if total else None)
                       for row, total in zip(exits, risk)]
            incidence = [([_exact(value / total, 'cohort cumulative incidence', 12000)
                           for value in row] if total else None)
                         for row, total in zip(cumulative_exits, entrants)]
            spell_cohorts.append(dict(entry_step=entry_step, spell_age=spell_age,
                                      destination_mass=entrants,
                                      uninterrupted_mass=surviving,
                                      conditional_survival=conditional,
                                      pre_transition_risk_mass=risk,
                                      exit_mass=exits,
                                      conditional_exit_hazards=hazards,
                                      cumulative_exit_mass=cumulative_exits,
                                      conditional_cumulative_exit_incidence=incidence))
        uninterrupted_destination = [
            _exact(sum((value for (d, _), value in destination_survivor.items()
                        if d == destination), F(0)), 'first destination spell total', 12000)
            for destination in range(3)]
        conditional_uninterrupted = [
            _exact(value / total, 'conditional first destination spell survival', 12000)
            if total else None
            for value, total in zip(uninterrupted_destination, cumulative_first_exit)]
        next_exited_mass = {}
        for (first_destination, state, age), value in exited_mass.items():
            for destination, probability in enumerate(matrices[age - 1][state]):
                key = (first_destination, destination, age + 1 if destination == state else 1)
                next_exited_mass[key] = _exact(next_exited_mass.get(key, F(0)) + value * probability,
                                               'first exit endpoint mass', 12000)
        # New first exits arrive at age one at this endpoint. They do not take
        # a second transition in the step that created them.
        for destination, value in enumerate(first_exit):
            key = (destination, destination, 1)
            next_exited_mass[key] = _exact(next_exited_mass.get(key, F(0)) + value,
                                           'first exit endpoint mass', 12000)
        exited_mass = {key: value for key, value in next_exited_mass.items() if value}
        destination_endpoint = [[_exact(sum((value for (d, s, _), value in exited_mass.items()
                                             if d == destination and s == state), F(0)),
                                        'first exit endpoint total', 12000)
                                 for state in range(3)] for destination in range(3)]
        conditional_endpoints = [([_exact(value / total, 'conditional first exit endpoint share', 12000)
                                    for value in row] if total else None)
                                 for row, total in zip(destination_endpoint, cumulative_first_exit)]
        survivor = {age + 1: _exact(value * matrices[age - 1][origin][origin], 'survivor mass', 12000)
                    for age, value in survivor.items() if value * matrices[age - 1][origin][origin]}
        shares = tuple(_exact(sum((v for (s, _), v in mass.items() if s == j), F(0)), 'state share', 12000) for j in range(3))
        if min(shares) < 0 or sum(shares) != 1:
            raise ValueError('duration mass conservation failed')
        survivor_total = _exact(sum(survivor.values(), F(0)), 'survivor total', 12000)
        if survivor_total + sum(cumulative_first_exit) != 1:
            raise ValueError('first exit mass conservation failed')
        if any(group['uninterrupted_mass'] < 0 or
               sum(group['cumulative_destination_mass']) + group['uninterrupted_mass']
               != group['initial_mass'] for group in initial_age_groups):
            raise ValueError('initial age first exit conservation failed')
        if (sum(group['pre_transition_risk_mass'] for group in initial_age_groups) != at_risk or
                sum(group['uninterrupted_mass'] for group in initial_age_groups) != survivor_total):
            raise ValueError('initial age risk or survival does not sum to pooled mass')
        if any(sum(group[field][d] for group in initial_age_groups) != pooled[d]
               for field, pooled in (('destination_mass', first_exit),
                                     ('cumulative_destination_mass', cumulative_first_exit))
               for d in range(3)):
            raise ValueError('initial age first exits do not sum to pooled exits')
        if any(min(row) < 0 or sum(row) != total
               for row, total in zip(destination_endpoint, cumulative_first_exit)):
            raise ValueError('first exit destination endpoint row conservation failed')
        if any(sum(row[state] for row in destination_endpoint)
               + (survivor_total if state == origin else 0) != shares[state]
               for state in range(3)):
            raise ValueError('first exit destination endpoint column conservation failed')
        if any(sum(cohort['cumulative_exit_mass'][d]) + cohort['uninterrupted_mass'][d]
               != cohort['destination_mass'][d] for cohort in spell_cohorts for d in range(3)):
            raise ValueError('cohort destination exit conservation failed')
        if any(sum(cohort['exit_mass'][d][n] for cohort in spell_cohorts)
               != destination_spell_exits[d][n] for d in range(3) for n in range(3)):
            raise ValueError('cohort destination exits do not sum to pooled exits')
        if any(sum(cohort['uninterrupted_mass'][d] for cohort in spell_cohorts)
               != uninterrupted_destination[d] for d in range(3)):
            raise ValueError('first destination cohort conservation failed')
        if any(sum(cumulative_destination_spell_exits[d]) + uninterrupted_destination[d]
               != cumulative_first_exit[d] for d in range(3)):
            raise ValueError('first destination exit conservation failed')
        if any(value < 0 or value > destination_endpoint[d][d]
               for d, value in enumerate(uninterrupted_destination)):
            raise ValueError('first destination spell conservation failed')
        first_exit_history.append(dict(step=t, at_risk_mass=at_risk,
                                       initial_age_groups=initial_age_groups,
                                       conditional_destination_hazards=conditional_hazards,
                                       destination_mass=first_exit,
                                       cumulative_destination_mass=cumulative_first_exit,
                                       destination_endpoint_mass=destination_endpoint,
                                       conditional_endpoint_shares_by_destination=conditional_endpoints,
                                       first_destination_spell_cohorts=spell_cohorts,
                                       first_destination_spell_risk_mass=destination_spell_risk,
                                       first_destination_spell_exit_mass=destination_spell_exits,
                                       conditional_first_destination_spell_exit_hazards=destination_spell_hazards,
                                       cumulative_first_destination_spell_exit_mass=cumulative_destination_spell_exits,
                                       uninterrupted_first_destination_mass=uninterrupted_destination,
                                       conditional_uninterrupted_first_destination=conditional_uninterrupted,
                                       uninterrupted_initial_state=survivor_total))
        history.append(dict(step=t, state_shares=shares,
                            uninterrupted_initial_state=survivor_total,
                            state_age_mass=[dict(state='EUN'[s], consecutive_periods=a, mass=v)
                                            for (s, a), v in sorted(mass.items())]))
    return _jsonable(dict(schema='institutional-lab/prevalent-duration-labor/v1',
        initial_state=initial_state, initial_age_weights=weights, horizon=horizon,
        history=history, first_exit_history=first_exit_history,
        first_exit_accounting='E/U/N destination order; first exit is assigned once at the first state change. Conditional hazards divide destination mass by the pre-transition uninterrupted mass and are null when that mass is zero.',
        initial_age_group_accounting='Each group retains its initial age and initial mass, including zero-weight groups. E/U/N first-exit hazards divide by the group pre-transition uninterrupted risk; zero risk gives a null vector. Cumulative exit incidence and survival divide by fixed initial mass; zero initial mass gives null values. Returns never restore risk.',
        first_exit_endpoint_accounting='Rows are first-exit destinations E/U/N and columns are endpoint states E/U/N. Conditional endpoint rows condition on a first exit to that destination by this step and are null when its cumulative mass is zero. Endpoint membership does not imply uninterrupted residence after first exit.',
        first_destination_exit_accounting='Rows are first destinations E/U/N; columns are next states E/U/N. Risk is uninterrupted first-destination mass before this transition, excluding new first exits on this step. Exit hazards condition on that risk and are null for zero-risk rows. Cumulative exits count each spell only once.',
        first_destination_cohort_accounting='Each cohort entered its first destination at entry_step. Spell age is one at entry. Conditional survival divides uninterrupted mass by that fixed cohort’s destination entry mass; it is null for zero entrants.',
        first_destination_cohort_exit_accounting='Exit tables have destination rows and next-state columns. Pre-transition risk excludes entrants on this step; exit hazards are null for zero risk. Conditional cumulative exit incidence divides by fixed destination entry mass and is null for zero entrants.',
        first_destination_spell_accounting='E/U/N order. Mass first exits to the destination by this step and stays there without interruption through this endpoint. Conditional values divide by cumulative first exits to that destination and are null when zero.',
        endpoint_shares=history[-1]['state_shares'] if history else tuple(F(i == origin) for i in range(3)),
        expected_state_periods=occupancy,
        period_accounting='Occupancy sums indices 0..horizon-1; initial period included, endpoint excluded.',
        limitations=['The initial age distribution and age-specific matrices are stipulated, not estimated from spell data.',
            'A state stay increments consecutive age; a state change resets it to one. Uninterrupted mass excludes returns.',
            'No individual validation, causal inference, elapsed-duration correction, or whole-society validation is implied.']))
