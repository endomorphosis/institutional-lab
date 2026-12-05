"""Read-only assignment and contrast preflight; never imports a society engine."""
import argparse
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import permutations, product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BOOLS = (False, True)
FACTORS = ("joint_at_request", "standing_channel_live", "exit_enabled")
CELLS = tuple(product(BOOLS, repeat=3))
REGIMES = ("neo_monarchy", "resident_vote", "hereditary")
ENVS = ("abundant", "constrained")
SEED_PREFIX = "institutional-lab/fiscal-channel-exit/v1:"
REFERENCE_FILES = (
    "validation/regime_admission_exit_prospective/design.json",
    "validation/regime_capacity_exit_prospective/design.json",
    "validation/regime_deprivation_prospective/design.json",
    "validation/regime_placement_exit/design.json",
    "validation/regime_destination_admission_prospective/design.json",
)
PINNED_FILES = (*REFERENCE_FILES, "institutional_lab/integrated_society.py",
                "institutional_lab/household_migration.py", "institutional_lab/exit_placement_assay.py",
                "institutional_lab/integrated_ledger.py", "validation/treasury_exit_readiness/assay.py",
                "docs/SPLIT_CUSTODY_PAYMENTS.md")


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")


def seeds():
    return [int.from_bytes(hashlib.sha256(f"{SEED_PREFIX}{i}".encode()).digest()[:4], "big")
            for i in range(2)]


def ordered_keys(design):
    """Physical focal site is independent of the initial regime placement."""
    return [
        (env, seed, tuple(placement), site, j, rail, exit_on)
        for env, seed, placement, site in product(
            design["environments"], design["seeds"], design["placements"], design["focal_sites"]
        )
        for j, rail, exit_on in CELLS
    ]


def score_cells(cells):
    """Exact three-factor contrast for one regime/scope and one common roster."""
    if len(cells) != 8 or any(
        type(key) is not tuple or len(key) != 3 or any(type(bit) is not bool for bit in key)
        for key in cells
    ) or set(cells) != set(CELLS):
        raise ValueError("require all eight exact Boolean keys")
    denom = None
    rates = {}
    for key in CELLS:
        n, d = cells[key]
        if type(n) is not int or type(d) is not int or not 0 <= n <= d or d == 0:
            raise ValueError("invalid focal roster/count")
        if denom is not None and denom != d:
            raise ValueError("denominator changed across paired cells")
        if not key[2] and n:
            raise ValueError("a focal resident moved in exit-off arm")
        denom = d
        rates[key] = Fraction(n, d)

    def rail_effect(joint):
        return ((rates[joint, True, True] - rates[joint, True, False])
                - (rates[joint, False, True] - rates[joint, False, False]))

    return rail_effect(False) - rail_effect(True)


def preflight(design, root=ROOT):
    if design["schema"] != "institutional-lab/fiscal-channel-exit-prospective/v1":
        raise ValueError("wrong design schema")
    if (design["seed_prefix_utf8"] != SEED_PREFIX or design["seed_indices"] != [0, 1]
            or design["seeds"] != seeds() or any(type(x) is not int for x in design["seeds"])):
        raise ValueError("incorrect seed receipt")
    if (design["environments"] != list(ENVS) or design["initial_regimes"] != list(REGIMES)
            or design["placements"] != [list(p) for p in permutations(REGIMES)]
            or design["focal_sites"] != [0, 1, 2]
            or any(type(i) is not int for i in design["focal_sites"])):
        raise ValueError("incorrect placement design")
    if design["phase_tick"] != 4 or design["baseline"] != {
        "settings_reference": "institutional_lab/exit_placement_assay.py:SETTINGS",
        "overrides": {"group_capacity": 36, "conflict_enabled": False, "resistance_enabled": False,
                      "reproductive_enabled": True, "endogenous_enforcement": False,
                      "horizon": 4, "exit_enabled": False},
    }:
        raise ValueError("incorrect baseline contract")
    if design["execution"] != {
        "design_only": True, "execute_once_after_exact_review": True, "never_run_frozen_panels": [404, 412],
        "phase_branches_rejoin_baseline": False, "baseline_worlds": 24, "focal_openings": 72, "branches": 576,
    }:
        raise ValueError("incorrect execution contract")
    gate = design["gate"]
    if (gate["standing_food_units"], gate["discretionary_food_units"], gate["protected_floor"]) != (
        2, 1, "treasury_reserve + governance_food"
    ):
        raise ValueError("incorrect payment schedule")
    if any(gate[k] != list(BOOLS) or any(type(x) is not bool for x in gate[k]) for k in FACTORS):
        raise ValueError("incorrect gate design")
    if set(design["pinned_inputs"]) != set(PINNED_FILES):
        raise ValueError("incorrect input manifest")
    for path, pin in design["pinned_inputs"].items():
        data = (root / path).read_bytes()
        if pin != {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}:
            raise ValueError(f"pinned input changed: {path}")
    refs = design["checked_reference_seeds"]
    if set(refs) != set(REFERENCE_FILES):
        raise ValueError("incomplete seed comparison")
    for path, expected in refs.items():
        if json.loads((root / path).read_bytes())["seeds"] != expected or set(expected) & set(seeds()):
            raise ValueError(f"seed reference mismatch or overlap: {path}")
    keys = ordered_keys(design)
    counts = Counter((env, seed, site, placement[site], j, rail, exit_on)
                     for env, seed, placement, site, j, rail, exit_on in keys)
    if len(keys) != len(set(keys)) or len(keys) != 576 or set(counts.values()) != {2}:
        raise ValueError("unbalanced assignments")
    baselines = {k[:3] for k in keys}
    openings = {k[:4] for k in keys}
    if (len(baselines), len(openings)) != (24, 72):
        raise ValueError("incorrect phase coverage")
    return {
        "scope": "design only; no simulation execution",
        "design_canonical_sha256": hashlib.sha256(canonical(design)).hexdigest(),
        "ordered_key_sha256": hashlib.sha256(canonical(keys)).hexdigest(),
        "baseline_worlds_planned": len(baselines),
        "focal_openings_planned": len(openings),
        "branches_planned": len(keys),
        "assignments_per_block_site_regime_cell": 2,
        "reference_seed_sets_checked": len(refs),
        "pinned_inputs_verified": len(PINNED_FILES),
    }


def pretty(data):
    return json.dumps(data, indent=2, sort_keys=True) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    receipt = pretty(preflight(json.loads((HERE / "design.json").read_bytes())))
    if args.check and (HERE / "preflight.json").read_text() != receipt:
        raise SystemExit("preflight receipt mismatch")
    print(receipt, end="")


if __name__ == "__main__":
    main()
