"""Freeze a new-seed panel and score complete future matrix receipts without running worlds."""

import argparse
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
DESIGN = Path(__file__).with_name("design.json")
DESIGN_SHA256 = "71dd938130fc2cb35509e26d466f6a956d2b7a5328e311e65c8c1e325444ad54"
RESULT = "institutional-lab/founder-deprivation-prospective-matrices/v1"
TRANSFER = "validation/regime_deprivation_transfer/report.json"
PLACEMENT_DESIGN = "validation/regime_placement_exit/design.json"


def _unique_fields(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate JSON field: {key}")
        result[key] = value
    return result


def _parse(raw):
    return json.loads(raw, object_pairs_hook=_unique_fields)


def _read(path, pin):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != pin["sha256"] or ("bytes" in pin and len(raw) != pin["bytes"]):
        raise ValueError(f"pinned file mismatch: {path}")
    return raw


def _load():
    design = _parse(_read(DESIGN, {"sha256": DESIGN_SHA256}))
    for group in ("implementation_reference_files", "development_reports"):
        for name, receipt in design[group].items():
            _read(ROOT / name, receipt)
    inherited = _parse((ROOT / PLACEMENT_DESIGN).read_bytes())
    for key in ("ticks", "settings", "environments"):
        if design[key] != inherited[key]:
            raise ValueError(f"frozen settings differ from development placement design: {key}")
    seeds = [int.from_bytes(sha256((design["seed_prefix_utf8"] + str(i)).encode("utf-8")).digest()[:4], "big")
             for i in design["seed_indices"]]
    if (design["seeds"] != seeds or len(set(seeds)) != 8
            or design["development_seeds"] != inherited["seeds"]
            or set(seeds) & set(inherited["seeds"])
            or design["placements"] != list(map(list, permutations(design["roles"])))):
        raise ValueError("frozen seed or placement design mismatch")
    if design["founder_count_per_origin_per_pair"] != inherited["settings"]["founders_per_group"]:
        raise ValueError("frozen founder denominator mismatch")
    transfer = _parse((ROOT / TRANSFER).read_bytes())
    baseline = {}
    for comparator in design["roles"][1:]:
        profile = transfer["comparisons"][comparator]["full_panel_equal_ecology_endpoints"]
        baseline[comparator] = Fraction(profile["streak_only_q0"]), Fraction(profile["death_only_q1"])
    return design, baseline


def _at(ends, q):
    return (1-q)*ends[0] + q*ends[1]


def _sign(value):
    return "negative" if value < 0 else "positive" if value > 0 else "tie"


def _baseline_grid(design, ends):
    return {label: {"rate": str(value), "sign": _sign(value)}
            for label in design["secondary_death_weight_grid_q"]
            for value in (_at(ends, Fraction(label)),)}


def preflight():
    design, baseline = _load()
    n = len(design["environments"]) * len(design["seeds"]) * len(design["placements"])
    baseline_grid = {key: _baseline_grid(design, ends) for key, ends in baseline.items()}
    if any(grid[design["primary_death_weight_q"]]["sign"] != "negative" for grid in baseline_grid.values()):
        raise ValueError("primary development sign incompatible with registered direction")
    return {
        "schema": "institutional-lab/founder-deprivation-prospective-preflight/v1",
        "design_sha256": DESIGN_SHA256,
        "source_parent": design["parent"],
        "development_reports": design["development_reports"],
        "implementation_reference_file_count": len(design["implementation_reference_files"]),
        "seeds": design["seeds"],
        "environments": design["environments"],
        "placements": design["placements"],
        "exit_enabled": design["exit_enabled"],
        "ticks": design["ticks"],
        "settings": design["settings"],
        "prospective_execution": "not_run",
        "future_paired_cells": n,
        "future_worlds": 2*n,
        "founders_per_pair_per_origin": design["founder_count_per_origin_per_pair"],
        "denominators": {
            "founders_per_origin_per_seed_ecology_block": 60,
            "founders_per_origin_per_ecology": 480,
            "founders_per_origin_both_ecologies": 960,
        },
        "status_order_off_rows_and_on_columns": design["status_order"],
        "development_grid": baseline_grid,
        "primary_death_weight_q": design["primary_death_weight_q"],
        "primary_rule": {"negative": "direction_supported", "tie": "inconclusive", "positive": "direction_contradicted"},
        "result_schema": RESULT,
        "receipt_limit": "The reducer checks coverage and internal consistency, not authenticity of simulated execution.",
    }


def _fields(obj, keys, label):
    if type(obj) is not dict or obj.keys() != set(keys):
        raise ValueError(f"invalid fields: {label}")


def _matrix(obj, n):
    if (type(obj) is not list or len(obj) != 4 or
            any(type(row) is not list or len(row) != 4 for row in obj) or
            any(type(x) is not int or x < 0 for row in obj for x in row)
            or sum(map(sum, obj)) != n):
        raise ValueError("matrix must be 4x4 nonnegative integers with exact founder count")
    return obj


def _changes(matrix):
    # Off rows and on columns use status index 2*death + streak.
    return tuple(sum(
        n * (signal(j) - signal(i))
        for i, row in enumerate(matrix) for j, n in enumerate(row)
    ) for signal in (lambda k: k % 2, lambda k: k // 2))


def _collect(result, design):
    _fields(result, ("schema", "design_sha256", "pairs"), "result")
    if result["schema"] != RESULT or result["design_sha256"] != DESIGN_SHA256:
        raise ValueError("incorrect result schema or design SHA256")
    roles = design["roles"]
    n = design["founder_count_per_origin_per_pair"]
    blocks = tuple(product(design["environments"], design["seeds"]))
    placements = tuple(map(tuple, design["placements"]))
    expected = {(env, seed, p) for env, seed in blocks for p in placements}
    if type(result["pairs"]) is not list or len(result["pairs"]) != len(expected):
        raise ValueError("wrong paired-cell count")
    seen, openings = set(), {}
    totals = defaultdict(lambda: [0, 0])
    for pair in result["pairs"]:
        _fields(pair, ("environment", "seed", "placement", "opening_sha256", "matrix_by_origin"), "pair")
        env, seed, p = pair["environment"], pair["seed"], pair["placement"]
        if (type(env) is not str or type(seed) is not int or type(p) is not list
                or any(type(role) is not str for role in p)):
            raise ValueError("invalid environment, seed or placement")
        key = (env, seed, tuple(p))
        if key not in expected or key in seen:
            raise ValueError("unexpected or duplicate paired cell")
        seen.add(key)
        digests = pair["opening_sha256"]
        _fields(digests, ("off", "on"), "opening_sha256")
        off, on = digests["off"], digests["on"]
        if type(off) is not str or re.fullmatch("[0-9a-f]{64}", off) is None or on != off:
            raise ValueError("invalid or unequal pair opening SHA256")
        if openings.setdefault((env, seed), off) != off:
            raise ValueError("unequal opening SHA256 across placements in one ecology-seed block")
        origins = pair["matrix_by_origin"]
        _fields(origins, (*roles, "all_founders"), "matrix_by_origin")
        matrices = {role: _matrix(origins[role], n) for role in roles}
        all_founders = _matrix(origins["all_founders"], n*len(roles))
        if any(all_founders[i][j] != sum(m[i][j] for m in matrices.values())
               for i, j in product(range(4), repeat=2)):
            raise ValueError("all_founders differs from sum of origin matrices")
        for role, matrix in matrices.items():
            total = totals[env, seed, role]
            for k, delta in enumerate(_changes(matrix)):
                total[k] += delta
    if seen != expected:
        raise ValueError("incomplete paired cells")
    return blocks, len(placements)*n, openings, totals


def _endpoints(ends):
    return {"streak_only_q0": str(ends[0]), "death_only_q1": str(ends[1])}


def score(receipt):
    design, baseline = _load()
    blocks, n, openings, totals = _collect(receipt, design)
    primary = Fraction(design["primary_death_weight_q"])
    neo = design["roles"][0]
    comparisons = {}
    for comparator, development in baseline.items():
        per_block = {
            (env, seed): tuple(Fraction(x-y, n) for x, y in zip(
                totals[env, seed, neo], totals[env, seed, comparator], strict=True))
            for env, seed in blocks
        }
        # The preflight fixes equal seed counts in each ecology and identical per-block denominators.
        pooled = tuple(sum(values)/len(blocks) for values in zip(*per_block.values(), strict=True))
        per_ecology = {}
        for env in design["environments"]:
            values = [ends for (e, _), ends in per_block.items() if e == env]
            ends = tuple(sum(xs)/len(values) for xs in zip(*values, strict=True))
            per_ecology[env] = {**_endpoints(ends), "primary_sign": _sign(_at(ends, primary))}
        grid = {}
        for label in design["secondary_death_weight_grid_q"]:
            q = Fraction(label)
            observed, prior = _at(pooled, q), _at(development, q)
            observed_sign, prior_sign = _sign(observed), _sign(prior)
            relationship = (
                "development_tie_no_direction" if prior_sign == "tie" else
                "inconclusive" if observed_sign == "tie" else
                "same_strict_direction" if observed_sign == prior_sign else "opposite_strict_direction"
            )
            grid[label] = {"prospective_rate": str(observed), "prospective_sign": observed_sign,
                           "development_rate": str(prior), "development_sign": prior_sign,
                           "relationship": relationship}
        observed = _at(pooled, primary)
        comparisons[comparator] = {
            **_endpoints(pooled),
            "primary": {"q": str(primary), "rate": str(observed), "sign": _sign(observed),
                        "direction": {"negative": "direction_supported", "tie": "inconclusive",
                                      "positive": "direction_contradicted"}[_sign(observed)]},
            "secondary_grid": grid,
            "by_ecology": per_ecology,
            "by_seed_ecology": [
                {"environment": env, "seed": seed, **_endpoints(ends),
                 "primary_rate": str(_at(ends, primary)), "primary_sign": _sign(_at(ends, primary))}
                for (env, seed), ends in per_block.items()
            ],
        }
    return {
        "schema": "institutional-lab/founder-deprivation-prospective-score/v1",
        "design_sha256": DESIGN_SHA256,
        "receipt_limit": "Complete supplied matrices accepted structurally; their simulated provenance is not authenticated.",
        "inference_limit": "Synthetic panel, no sampling inference, no assumption comparators are independent.",
        "block_opening_digests": [
            {"environment": env, "seed": seed, "sha256": digest}
            for (env, seed), digest in sorted(openings.items())
        ],
        "comparisons": comparisons,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="action", required=True)
    pre = cmds.add_parser("preflight")
    scored = cmds.add_parser("score")
    scored.add_argument("input", type=Path)
    for cmd in (pre, scored):
        cmd.add_argument("--output", type=Path)
    args = parser.parse_args()
    if args.output is not None:
        design = _parse(_read(DESIGN, {"sha256": DESIGN_SHA256}))
        protected = [DESIGN, *(ROOT / name for key in ("development_reports", "implementation_reference_files")
                              for name in design[key])]
        if args.action == "score":
            protected.extend((args.input, DESIGN.with_name("preflight.json")))
        if any(args.output.resolve() == path.resolve() or
               (args.output.exists() and path.exists() and args.output.samefile(path)) for path in protected):
            parser.error("output aliases a pinned input, registered preflight, or supplied matrix receipt")
    if args.action == "preflight":
        result = preflight()
    else:
        raw = args.input.read_bytes()
        result = {**score(_parse(raw)), "input_sha256": sha256(raw).hexdigest()}
    data = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(data, end="")
    else:
        args.output.write_text(data, encoding="utf-8")


if __name__ == "__main__":
    main()
