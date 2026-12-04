"""Post hoc onset timing of adjacent reached zero meals, without rerunning worlds."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import os
from pathlib import Path

from validation.regime_deprivation_prospective import assay, execute, harm_order

MODES = ("off", "on")


def first_ending_tick(meals):
    """One-based scheduled tick ending the first literal 00, or None."""
    if type(meals) is not str or not meals or set(meals) - set("012-"):
        raise ValueError("invalid scheduled meal record")
    for ending_tick, (previous, current) in enumerate(zip(meals, meals[1:]), 2):
        if previous == current == "0":
            return ending_tick
    return None


def prefix_envelope(counts, denominator):
    """Sharp normalized range over nonnegative nonincreasing cutoff weights."""
    if (not counts or any(type(x) is not int for x in counts)
            or type(denominator) is not int or denominator <= 0):
        raise ValueError("expected integer contrasts and positive integer denominator")
    means = [Fraction(sum(counts[:n]), n) for n in range(1, len(counts) + 1)]
    low, high = min(means), max(means)
    return {
        "prefix_mean_counts": [str(value) for value in means],
        "prefix_mean_rates": [str(value / denominator) for value in means],
        "sharp_count_interval": [str(low), str(high)],
        "sharp_rate_interval": [str(low / denominator), str(high / denominator)],
        "minimizing_prefix_end_ticks": [t for t, x in enumerate(means, 2) if x == low],
        "maximizing_prefix_end_ticks": [t for t, x in enumerate(means, 2) if x == high],
    }


def _arm_counts(histogram, ticks, denominator):
    if sum(histogram.values()) != denominator:
        raise ValueError("fixed origin founder denominator mismatch")
    onset = [histogram[t] for t in ticks]
    return {
        "first_streak_count_by_tick": onset,
        "no_observed_streak_count": histogram[None],
        "cumulative_streak_count_by_tick": [sum(onset[:n]) for n in range(1, len(ticks) + 1)],
    }


def _origin_counts(table, role, ticks, denominator):
    counts = {mode: _arm_counts(table[role, mode], ticks, denominator) for mode in MODES}
    return {
        **counts,
        "exit_on_minus_off_cumulative_counts": [
            on - off for off, on in zip(
                counts["off"]["cumulative_streak_count_by_tick"],
                counts["on"]["cumulative_streak_count_by_tick"], strict=True,
            )
        ],
    }


def _contrasts(origins, roles, denominator, *, detail=True):
    neo = origins[roles[0]]["exit_on_minus_off_cumulative_counts"]
    result = {}
    for role in roles[1:]:
        other = origins[role]["exit_on_minus_off_cumulative_counts"]
        gap = [n - o for n, o in zip(neo, other, strict=True)]
        entry = {"difference_of_changes_counts_by_tick": gap}
        if detail:
            entry.update(
                difference_of_changes_rates_by_tick=[str(Fraction(x, denominator)) for x in gap],
                nonincreasing_cutoff_weight_envelope=prefix_envelope(gap, denominator),
            )
        result[role] = entry
    return result


def _summarize(trace, receipt, design):
    roles = design["roles"]
    environments = design["environments"]
    ticks = list(range(2, design["ticks"] + 1))
    n = design["founder_count_per_origin_per_pair"]
    block_n = len(design["placements"]) * n
    matrices = {
        (pair["environment"], pair["seed"], tuple(pair["placement"])): pair["matrix_by_origin"]
        for pair in receipt["pairs"]
    }
    scopes = {name: defaultdict(Counter) for name in [*environments, "pooled"]}
    blocks = []
    for block in trace["blocks"]:
        env, seed = block["environment"], block["seed"]
        block_table = defaultdict(Counter)
        # The receipt has already checked the trace's founder, arm, and digest contract.
        for arm in block["arms"]:
            placement = arm["placement"]
            gate = arm["exit_enabled"]
            mode = "on" if gate else "off"
            onset = defaultdict(Counter)
            for (_, site), meals in zip(block["founders"], arm["meals"], strict=True):
                onset[placement[site]][first_ending_tick(meals)] += 1
            for role in roles:
                table = matrices[env, seed, tuple(placement)][role]
                # The prior binary streak indicator is the odd status bit in either arm.
                axis = list(zip(*table, strict=True)) if gate else table
                endpoint = sum(sum(axis[i]) for i in (1, 3))
                histogram = onset[role]
                if sum(histogram.values()) != n or sum(histogram[t] for t in ticks) != endpoint:
                    raise ValueError("timed streak endpoint disagrees with validated harm matrix")
                block_table[role, mode].update(histogram)
                scopes[env][role, mode].update(histogram)
                scopes["pooled"][role, mode].update(histogram)
        origins = {role: _origin_counts(block_table, role, ticks, block_n) for role in roles}
        blocks.append({
            "environment": env, "seed": seed,
            "neo_minus_comparator": _contrasts(origins, roles, block_n, detail=False),
        })

    report = {}
    for scope, table in scopes.items():
        denominator = block_n * len(design["seeds"]) * (len(environments) if scope == "pooled" else 1)
        origins = {role: _origin_counts(table, role, ticks, denominator) for role in roles}
        report[scope] = {
            "founder_pairs_per_origin": denominator,
            "origin_counts": origins,
            "neo_minus_comparator": _contrasts(origins, roles, denominator),
        }
    return report, blocks


def replay(path=harm_order.SOURCE):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != harm_order.SOURCE_SHA256:
        raise ValueError("frozen execution trace SHA256 mismatch")
    preflight = execute._frozen_preflight()
    design, _ = assay._load()
    trace = assay._parse(raw)
    receipt = execute._matrix_receipt(trace, design)
    assay._collect(receipt, design)
    matrix_hash = sha256(execute._compact(receipt)).hexdigest()
    if matrix_hash != harm_order.MATRIX_SHA256:
        raise ValueError("reconstructed receipt does not match the retained execution matrix hash")
    scopes, blocks = _summarize(trace, receipt, design)
    return {
        "schema": "institutional-lab/founder-deprivation-post-hoc-streak-timing/v1",
        "source_trace": {
            "path": harm_order.SOURCE_RELPATH, "sha256": harm_order.SOURCE_SHA256, "bytes": len(raw),
        },
        "design_sha256": assay.DESIGN_SHA256,
        "preflight_sha256": sha256(preflight).hexdigest(),
        "reconstructed_matrix_sha256": matrix_hash,
        "cutoff_ticks": list(range(2, design["ticks"] + 1)),
        "founder_pairs_per_origin_per_block": len(design["placements"]) * design["founder_count_per_origin_per_pair"],
        "scopes": scopes,
        "ecology_seed_block_contrasts": blocks,
        "scope": [
            "Post hoc re-scoring of the pinned synthetic panel; no new worlds or changed prospective score.",
            "First observed streak is the earliest ending tick of a literal adjacent 00 in the scheduled "
            "meal record. An unreached phase (-) breaks adjacency; no observed streak is neither an imputation "
            "nor a death time. Once a streak is observed, the founder is included at every later cutoff.",
            "One denominator per founding origin counts founder-by-placement pairs, not unique people across "
            "placements. Exit-on minus exit-off is computed within origin, then Neo minus comparator. "
            "Pooled counts retain balanced ecology weights; negative is lower relative change, not lower harm in "
            "either arm or a common individual outcome.",
            "The same nonnegative nonincreasing cutoff weights, normalized to one, apply to all arms and origins "
            "in each comparison. Appending zero after the final weight, the weights decompose into a convex combination of "
            "uniform prefixes with coefficients prefix length times successive weight drops. Exact extrema "
            "occur at a prefix; all intermediate scores are possible by mixing attaining prefixes.",
            "These post hoc trajectories and weights do not establish statistical reliability, causal mediation, "
            "empirical welfare, or policy advice. A nonzero early contrast is a finite panel count, not evidence "
            "of a general timing effect.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", nargs="?", type=Path, default=harm_order.SOURCE)
    parser.add_argument("--output", type=Path, help="new path (never overwritten)")
    args = parser.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        parser.error("refusing to overwrite an existing file")
    data = execute._pretty(replay(args.trace))
    if args.output is None:
        print(data.decode("utf-8"), end="")
    else:
        execute._write_new(args.output, data)


if __name__ == "__main__":
    main()
