"""Read-only rational mixed-equilibrium witness for one archived normal form."""

import argparse
from fractions import Fraction as Q
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path

from .coalition_enforcement_game import ACTIONS, continuation_profiles, terminal_outcome
from .coalition_outcome_support import SOURCE, SOURCE_SCHEMA, SOURCE_SHA256, _archived_game, _case

N = len(ACTIONS)
OUTCOMES = ("lawful", "capture", "incumbent")
OUTPUT_SCHEMA = "institutional-lab/archived-coalition-mixed-witness-v1"


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def _table(game):
    profiles = continuation_profiles(game)
    _check(profiles == tuple(product(ACTIONS, repeat=2)), "expected exactly the full archived 3x3 action set")
    cells = {}
    for profile in profiles:
        outcome = terminal_outcome(game, "harm", profile)
        cells[profile] = {
            "actor_payoffs": outcome.actor_payoffs,
            "administrative_controller_label": outcome.controller,
            "synthetic_operation_debit": outcome.total_operation_spent,
        }
    return tuple(tuple(cells[(a, b)] for b in ACTIONS) for a in ACTIONS)


def _extract_family(table):
    """Check reduction and derive the two indifference roots on the exact table."""
    _check(len(table) == N and all(len(row) == N for row in table), "expected 3x3 payoff table")
    u = tuple(tuple(cell["actor_payoffs"][0] for cell in row) for row in table)
    v = tuple(tuple(cell["actor_payoffs"][1] for cell in row) for row in table)
    dominated = tuple(u[0][j]-u[1][j] for j in range(N))
    _check(all(gain > 0 for gain in dominated), "row order not strictly dominated by stand")
    _check(all(v[i][0] == v[i][2] for i in (0, 2)), "column stand/capture payoffs differ on remaining rows")
    # Row stand vs capture depends only on column mass on order.
    row_gain = tuple(u[0][j]-u[2][j] for j in range(N))
    row_constant, row_slope = row_gain[0], row_gain[1]-row_gain[0]
    _check(row_gain[0] == row_gain[2] and row_gain[0] > 0 > row_gain[1],
           "row indifference and corner exclusions no longer hold")
    # Column order vs either alternative depends only on row mass on stand.
    col_constant = v[2][1]-v[2][0]
    col_slope = (v[0][1]-v[0][0])-col_constant
    _check(col_constant < 0 < col_constant+col_slope, "column indifference and corner exclusions no longer hold")
    p, q = Q(-col_constant, col_slope), Q(-row_constant, row_slope)
    _check((p, q) == (Q(3, 5), Q(3, 4)), "archive no longer has declared equilibrium roots")
    return {
        "row_stand_minus_strictly_dominated_order_by_column": dominated,
        "column_stand_and_capture_payoffs_equal_only_asserted_on_undominated_rows": True,
        "row_stand_minus_capture_affine_in_column_order_mass_q": (row_constant, row_slope),
        "column_order_minus_either_alternative_affine_in_row_stand_mass_p": (col_constant, col_slope),
        "row_stand_mass_p": p,
        "column_order_mass_q": q,
        "column_capture_mass_z_interval": (Q(0), 1-q),
        "exhaustiveness_argument": (
            "Strict row dominance removes row order. Below the column indifference point p, column order has "
            "zero mass, but then row stand must have probability one. Above the point, column order must have "
            "probability one, but then row stand must have probability zero. Thus p equals its interior root. "
            "Both remaining row actions then have positive mass, forcing the interior q root. Column stand and "
            "capture share the residual mass in any nonnegative split; equal player payoffs do not merge their outcomes."
        ),
    }


def _pmf(values):
    _check(len(values) == N and all(type(v) in (Q, int) and v >= 0 for v in values)
           and sum(values) == 1, "expected three exact nonnegative probabilities totaling one")
    return tuple(map(Q, values))


def evaluate_profile(table, row_probabilities, column_probabilities):
    """Expected terminal outcomes and full unilateral regret, via independent product weights."""
    r, c = _pmf(row_probabilities), _pmf(column_probabilities)
    by_action = (
        tuple(sum(c[j]*table[i][j]["actor_payoffs"][0] for j in range(N)) for i in range(N)),
        tuple(sum(r[i]*table[i][j]["actor_payoffs"][1] for i in range(N)) for j in range(N)),
    )
    actual = tuple(sum(w*x for w, x in zip(probs, actions, strict=True))
                   for probs, actions in zip((r, c), by_action, strict=True))
    states = dict.fromkeys(OUTCOMES, Q(0))
    debit = Q(0)
    for i, j in product(range(N), repeat=2):
        weight, cell = r[i]*c[j], table[i][j]
        states[cell["administrative_controller_label"]] += weight
        debit += weight*cell["synthetic_operation_debit"]
    return {
        "row_probabilities": r, "column_probabilities": c,
        "all_pure_action_expected_payoffs": by_action,
        "expected_actor_payoffs": actual,
        "unilateral_regret": tuple(max(a)-u for a, u in zip(by_action, actual, strict=True)),
        "product_weighted_administrative_outcome_probabilities": states,
        "expected_synthetic_operation_debit": debit,
    }


def family_at(table, z):
    _check(type(z) in (int, Q) and 0 <= z <= Q(1, 4), "column capture mass must be exact in [0, 1/4]")
    z = Q(z)
    row_probabilities = (Q(3, 5), Q(0), Q(2, 5))
    column_probabilities = (Q(1, 4)-z, Q(3, 4), z)
    expected = evaluate_profile(table, row_probabilities, column_probabilities)
    _check(expected["unilateral_regret"] == (0, 0), "family point failed full-action regret check")
    _check(expected["product_weighted_administrative_outcome_probabilities"] ==
           {"lawful": Q(9, 20), "capture": z, "incumbent": Q(11, 20)-z},
           "terminal probabilities disagree with full product weights")
    _check(expected["expected_synthetic_operation_debit"] == Q(69, 20)+3*z,
           "synthetic debit disagrees with full product weights")
    return {"column_capture_mass_z": z, **expected}


def audit(archive):
    _check(archive["schema"] == SOURCE_SCHEMA, "unexpected archive schema")
    matches = [r for r in archive["cases"] if r["case"] == "no_pure"]
    _check(len(matches) == 1, "expected one frozen no-pure trace")
    raw = matches[0]
    observed, recorded = _case(raw)
    rows = observed["rounds"]
    _check([r["tick"] for r in rows] == [1, 2, 3, 4], "unexpected archived tick sequence")
    tables = []
    checks = []
    for row, event in zip(rows[:3], recorded[:3], strict=True):
        _check(row["observed_signal"] == "due_audit" and row["recorded_pure_equilibria"] == 0
               and row["selected_status"] == "unplayed" and event["operation_spent"] == 0,
               "archived tick not an unplayed due row with zero recorded operation debit")
        game = _archived_game(event, raw["initial_scenario"], event["target"])
        tables.append(_table(game))
        checks.append({"tick": row["tick"], "archived_continuation": "unplayed_no_pure_solution",
                       "archived_selected_operation_debit": event["operation_spent"]})
    _check(tables[0] == tables[1] == tables[2], "archived payoff/outcome tables differ")
    table = tables[0]
    family = _extract_family(table)
    final, event = rows[3], recorded[3]
    game = _archived_game(event, raw["initial_scenario"], event["target"])
    _check(final["selected_status"] == "lawful" and final["recorded_pure_equilibria"] == 1
           and len(continuation_profiles(game)) == 3, "unexpected archived fourth-tick control")
    return {
        "case": "no_pure",
        "frozen_rounds_verified": checks,
        "action_order_both_players": ACTIONS,
        "shared_full_terminal_table_unplayed_ticks_1_to_3": table,
        "independent_mixed_family": {
            **family,
            "row_probabilities_fixed": (Q(3, 5), Q(0), Q(2, 5)),
            "column_probabilities_affine_in_z_constant_then_slope": ((Q(1, 4), -1), (Q(3, 4), 0), (0, 1)),
            "outcome_probabilities_affine_in_z_constant_then_slope": {
                "lawful": (Q(9, 20), 0), "capture": (0, 1), "incumbent": (Q(11, 20), -1),
            },
            "expected_synthetic_operation_debit_affine_in_z_constant_then_slope": (Q(69, 20), 3),
            "all_action_regret_checks_at_endpoints_and_midpoint": [family_at(table, z) for z in (0, Q(1, 8), Q(1, 4))],
        },
        "archived_tick_4_not_a_mixed_replay": {"tick": 4, "available_joint_profile_count": 3,
                                               "recorded_pure_equilibria": 1, "selected_outcome": "lawful",
                                               "archived_selected_operation_debit": event["operation_spent"]},
    }


def replay(path=SOURCE):
    raw = Path(path).read_bytes()
    _check(sha256(raw).hexdigest() == SOURCE_SHA256, "frozen archive SHA256 mismatch")
    return {
        "schema": OUTPUT_SCHEMA,
        "source_archive": {"path": SOURCE.as_posix(), "bytes": len(raw), "sha256": SOURCE_SHA256},
        **audit(json.loads(raw)),
        "scope": [
            "Static, synthetic normal-form diagnostic on archived administrative choices. No world runs, replay of "
            "unplayed choices, observed mixed selection, calibrated frequencies, policy recommendation, or real-world use.",
            "The independent product distribution is a hypothetical mixed Nash family at one fixed decision table. "
            "The model archive did not select it; no cross-tick independence or continuation path is asserted.",
            "The first three archived rows remain unplayed and have zero selected-operation debit. Expected synthetic "
            "debit from a hypothetical mixed family is not actual spending, financing, or a later balance.",
            "Equal alternative column payoffs on two rows do not imply equal administrative outcomes. "
            "No full-game, joint-deviation, evolutionary, or regime result is inferred.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path, nargs="?", default=SOURCE)
    parser.add_argument("--output", type=Path, help="write a new file instead of stdout")
    args = parser.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        parser.error("refusing to overwrite an existing file")
    text = json.dumps(replay(args.archive), default=str, sort_keys=True, indent=2) + "\n"
    if args.output is None:
        print(text, end="")
    else:
        with args.output.open("x", encoding="utf-8") as stream:
            stream.write(text)


if __name__ == "__main__":
    main()
