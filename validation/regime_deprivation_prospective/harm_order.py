"""Post hoc audit of four joint founder-harm coordinates, without rerunning worlds."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
import os
from pathlib import Path

from validation.regime_deprivation_prospective import assay, execute

SOURCE = execute.TRACE_DEFAULT
SOURCE_RELPATH = "validation/regime_deprivation_prospective/execution_trace.json"
SOURCE_SHA256 = "ebd2f8ed28c54a446f0a9f04d9cca0515116e7ee649aa4c946cf7e0398269e12"
MATRIX_SHA256 = "1020270d6d9edf2f8cc1b3f0edcb02e5107015c17f921560a796f2c7d84a30c7"
COORDINATES = ("death", "streak", "either", "both")
UPSETS = {
    "death": (2, 3),
    "streak": (1, 3),
    "either": (1, 2, 3),
    "both": (3,),
}
ORIENTATIONS = (
    "all_tied", "neo_weakly_lower_change_on_all_coordinates",
    "neo_weakly_higher_change_on_all_coordinates", "mixed",
)


def _reconcile(coords):
    if coords["death"] + coords["streak"] != coords["either"] + coords["both"]:
        raise ValueError("four harm coordinates violate the inclusion-exclusion identity")
    return coords


def coordinate_orientation(deltas):
    """Label weak coordinatewise direction, not person-level or welfare dominance."""
    if type(deltas) is not dict or deltas.keys() != set(COORDINATES) or any(
            type(value) is not int for value in deltas.values()):
        raise ValueError("expected exactly four integer harm contrasts")
    values = tuple(_reconcile(deltas).values())
    if not any(values):
        return ORIENTATIONS[0]
    if max(values) <= 0:
        return ORIENTATIONS[1]
    if min(values) >= 0:
        return ORIENTATIONS[2]
    return ORIENTATIONS[3]


def _status_marginals(matrix):
    return {"off": [sum(row) for row in matrix], "on": [sum(col) for col in zip(*matrix, strict=True)]}


def _add(target, values):
    for mode, counts in values.items():
        for i, count in enumerate(counts):
            target[mode][i] += count


def _empty():
    return {"off": [0]*4, "on": [0]*4}


def _counts(marginals, denominator):
    if any(sum(marginals[mode]) != denominator for mode in ("off", "on")):
        raise ValueError("harm table founder denominator mismatch")
    result = {mode: _reconcile({key: sum(m[i] for i in indices) for key, indices in UPSETS.items()})
              for mode, m in marginals.items()}
    result["exit_on_minus_off"] = _reconcile({k: result["on"][k] - result["off"][k] for k in COORDINATES})
    return result


def _contrasts(counts, roles, denominator):
    neo = counts[roles[0]]["exit_on_minus_off"]
    result = {}
    for role in roles[1:]:
        other = counts[role]["exit_on_minus_off"]
        gap = {k: neo[k] - other[k] for k in COORDINATES}
        result[role] = {
            "difference_of_changes_counts": gap,
            "difference_of_changes_rates": {k: str(Fraction(v, denominator)) for k, v in gap.items()},
            "coordinate_orientation": coordinate_orientation(gap),
        }
    return result


def _aggregate(pairs, design):
    roles = design["roles"]
    environments = design["environments"]
    seeds = design["seeds"]
    n = design["founder_count_per_origin_per_pair"]
    per_block_n = len(design["placements"]) * n
    blocks = defaultdict(_empty)
    scopes = defaultdict(_empty)
    for pair in pairs:
        env, seed = pair["environment"], pair["seed"]
        for role in roles:
            marginals = _status_marginals(pair["matrix_by_origin"][role])
            _add(blocks[env, seed, role], marginals)
            _add(scopes[env, role], marginals)
            _add(scopes["pooled", role], marginals)

    summaries = {}
    for scope in [*environments, "pooled"]:
        denominator = per_block_n * len(seeds) * (len(environments) if scope == "pooled" else 1)
        counts = {role: _counts(scopes[scope, role], denominator) for role in roles}
        summaries[scope] = {
            "founder_pairs_per_origin": denominator,
            "origin_counts": counts,
            "neo_minus_comparator": _contrasts(counts, roles, denominator),
        }

    by_block = []
    orientation_counts = {role: Counter() for role in roles[1:]}
    for env in environments:
        for seed in seeds:
            counts = {role: _counts(blocks[env, seed, role], per_block_n) for role in roles}
            contrasts = _contrasts(counts, roles, per_block_n)
            for role, result in contrasts.items():
                orientation_counts[role][result["coordinate_orientation"]] += 1
            by_block.append({"environment": env, "seed": seed, "neo_minus_comparator": contrasts})

    for role in roles[1:]:
        pooled = summaries["pooled"]["neo_minus_comparator"][role]["difference_of_changes_rates"]
        for k, value in pooled.items():
            env_average = sum(Fraction(summaries[e]["neo_minus_comparator"][role]
                                       ["difference_of_changes_rates"][k]) for e in environments) / len(environments)
            block_average = sum(Fraction(b["neo_minus_comparator"][role]["difference_of_changes_rates"][k])
                                for b in by_block) / len(by_block)
            if Fraction(value) != env_average or env_average != block_average:
                raise ValueError("pooled rate must reproduce equal-ecology and equal-size-block means")
    return summaries, by_block, {role: {name: counts[name] for name in ORIENTATIONS}
                                for role, counts in orientation_counts.items()}


def replay(path=SOURCE):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("frozen execution trace SHA256 mismatch")
    preflight = execute._frozen_preflight()
    design, _ = assay._load()
    receipt = execute._matrix_receipt(assay._parse(raw), design)
    assay._collect(receipt, design)
    matrix_hash = sha256(execute._compact(receipt)).hexdigest()
    if matrix_hash != MATRIX_SHA256:
        raise ValueError("reconstructed receipt does not match the retained execution matrix hash")
    summaries, blocks, orientations = _aggregate(receipt["pairs"], design)
    return {
        "schema": "institutional-lab/founder-deprivation-post-hoc-harm-order/v1",
        "source_trace": {"path": SOURCE_RELPATH, "sha256": SOURCE_SHA256, "bytes": len(raw)},
        "preflight_sha256": sha256(preflight).hexdigest(),
        "design_sha256": assay.DESIGN_SHA256,
        "reconstructed_matrix_sha256": matrix_hash,
        "coordinate_order": list(COORDINATES),
        "definitions": {
            "death": "dead by final tick",
            "streak": "at least two adjacent reached meal phases of zero intake; absence breaks adjacency",
            "either": "death or streak or both",
            "both": "death and streak",
            "identity": "death + streak = either + both for counts, changes and contrasts",
        },
        "scopes": summaries,
        "founder_pairs_per_origin_per_block": len(design["placements"]) * design["founder_count_per_origin_per_pair"],
        "ecology_seed_block_contrasts": blocks,
        "ecology_seed_block_orientation_counts": orientations,
        "scope": [
            "Post hoc use of the pinned synthetic prospective execution trace; no new worlds or revised prospective scoring.",
            "Within fixed founding origins compute exit-on minus exit-off changes in binary harm frequencies; "
            "then compare neo-monarchy minus each comparator. Denominators count founder-by-placement pairs, not "
            "unique residents across placements. Balanced origin denominators preserve equal-ecology "
            "weighting when pooled.",
            "Negative means lower relative change in that coordinate, not necessarily lower harm in either arm. "
            "Weak coordinatewise direction describes four aggregate differences of changes only; it establishes "
            "neither participant-level improvements, welfare dominance, sampling evidence, nor empirical outcomes.",
            "These four coordinates are not independent. They satisfy inclusion-exclusion exactly; "
            "block rows reuse the same two environments and seed schedule.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trace", nargs="?", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output is not None and os.path.lexists(args.output):
        parser.error("refusing to overwrite an existing file")
    report = execute._pretty(replay(args.trace))
    if args.output is None:
        print(report.decode("utf-8"), end="")
    else:
        execute._write_new(args.output, report)


if __name__ == "__main__":
    main()
