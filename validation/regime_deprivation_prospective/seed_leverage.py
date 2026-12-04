"""Post hoc exact deletion robustness for complete two-ecology seed blocks."""

import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path

from validation.regime_deprivation_prospective import assay, execute, harm_order

HARM_PATH = Path(__file__).with_name("harm_order_report.json")
HARM_SHA256 = "86179fcca5a067c6914569f9bc5abff530b7d30173960d00205e2c9d6afea61b"
SCORE_PATH = Path(__file__).with_name("execution_score.json")
SCORE_SHA256 = "f014e500b1687ca549f7e1919a5b43d1556e4daa532ecaf7b9382c79bda0437d"
PRIMARY = "primary_equal_death_streak"
METRICS = (PRIMARY, *harm_order.COORDINATES)
SIGNS = ("negative", "tie", "positive")


def _sign(value):
    return "negative" if value < 0 else "positive" if value > 0 else "tie"


def deletion_profile(seed_gaps, n_per_seed):
    """Enumerate fixed-size deletions; witnesses break ties by ascending numeric IDs."""
    if (not seed_gaps or type(n_per_seed) is not int or n_per_seed <= 0
            or any(type(seed) is not int or seed < 0 for seed in seed_gaps)
            or any(type(value) not in (int, Fraction) for value in seed_gaps.values())):
        raise ValueError("expected exact seed-gap totals, unsigned IDs and positive block size")
    seeds = sorted(seed_gaps)
    total = sum(seed_gaps.values(), Fraction())
    sign = _sign(total)
    opposite = {"positive": "negative", "negative": "positive", "tie": None}[sign]
    first_tie, first_opposite = None, None
    levels = []

    for k in range(len(seeds)):
        denominator = (len(seeds) - k) * n_per_seed
        counts = dict.fromkeys(SIGNS, 0)
        low = high = None
        low_ids = high_ids = None
        for dropped in combinations(seeds, k):
            count = total - sum(seed_gaps[s] for s in dropped)
            label = _sign(count)
            counts[label] += 1
            if low is None or count < low:
                low, low_ids = count, dropped
            if high is None or count > high:
                high, high_ids = count, dropped
            if (label == "tie" and first_tie is None) or (label == opposite and first_opposite is None):
                witness = {"deleted_seed_count": k, "deleted_seeds": list(dropped), "rate": str(count / denominator)}
                if label == "tie":
                    first_tie = witness
                else:
                    first_opposite = witness
        if sum(counts.values()) != comb(len(seeds), k):
            raise ArithmeticError("incomplete whole-seed subset enumeration")
        levels.append({
            "deleted_seed_count": k,
            "retained_seed_count": len(seeds) - k,
            "retained_founder_pairs_per_origin": denominator,
            "sign_counts": counts,
            "attainable_rate_range": [str(low / denominator), str(high / denominator)],
            "canonical_minimizing_deleted_seeds": list(low_ids),
            "canonical_maximizing_deleted_seeds": list(high_ids),
        })

    return {
        "full_panel_count": str(total),
        "full_panel_rate": str(total / (len(seeds) * n_per_seed)),
        "full_panel_sign": sign,
        "first_tie": first_tie,
        "first_strict_opposite_sign": first_opposite,
        "by_deleted_seed_count": levels,
    }


def _source(path, digest):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != digest:
        raise ValueError(f"{path.name} SHA256 mismatch")
    return raw


def replay(trace=harm_order.SOURCE, harm_path=HARM_PATH, score_path=SCORE_PATH):
    harm_raw = _source(harm_path, HARM_SHA256)
    score_raw = _source(score_path, SCORE_SHA256)
    trace_raw = _source(Path(trace), harm_order.SOURCE_SHA256)
    harm = harm_order.replay(trace)
    if execute._pretty(harm) != harm_raw:
        raise ValueError("pinned harm report did not replay from the trace")
    frozen = execute.score_trace(trace_raw)
    if execute._pretty(frozen) != score_raw:
        raise ValueError("pinned prospective score did not replay from the trace")
    design, _ = assay._load()
    seeds = sorted(design["seeds"])
    environments = design["environments"]
    comparators = design["roles"][1:]
    n_per_ecology_seed = len(design["placements"]) * design["founder_count_per_origin_per_pair"]
    n_per_seed = n_per_ecology_seed * len(environments)
    blocks = {
        (row["environment"], row["seed"]): row["neo_minus_comparator"]
        for row in harm["ecology_seed_block_contrasts"]
    }
    if (len(blocks) != len(harm["ecology_seed_block_contrasts"])
            or set(blocks) != {(env, seed) for env in environments for seed in seeds}
            or harm["founder_pairs_per_origin_per_block"] != n_per_ecology_seed):
        raise ValueError("unexpected ecology-seed coverage or denominators")

    comparisons = {}
    for other in comparators:
        counts = {}
        for seed in seeds:
            row = {metric: sum(blocks[env, seed][other]["difference_of_changes_counts"][metric]
                               for env in environments) for metric in harm_order.COORDINATES}
            row[PRIMARY] = Fraction(row["death"] + row["streak"], 2)
            counts[seed] = row
        profiles = {metric: deletion_profile({s: row[metric] for s, row in counts.items()}, n_per_seed)
                    for metric in METRICS}
        original = harm["scopes"]["pooled"]["neo_minus_comparator"][other]
        if any(profiles[m]["full_panel_rate"] != original["difference_of_changes_rates"][m]
               for m in harm_order.COORDINATES):
            raise ValueError("whole-seed harm factors disagree with original full panel")
        frozen_primary = frozen["score"]["comparisons"][other]["primary"]
        if frozen_primary["q"] != "1/2" or profiles[PRIMARY]["full_panel_rate"] != frozen_primary["rate"]:
            raise ValueError("whole-seed primary factors disagree with original full panel")
        comparisons[other] = {
            "full_seed_block_numerators": [
                {"seed": seed, "contrast_counts": {m: str(row[m]) for m in METRICS}}
                for seed, row in counts.items()
            ],
            "metrics": profiles,
        }

    return {
        "schema": "institutional-lab/founder-deprivation-post-hoc-whole-seed-leverage/v1",
        "sources": {
            "execution_trace": {"bytes": len(trace_raw), "sha256": harm_order.SOURCE_SHA256},
            "execution_score": {"bytes": len(score_raw), "sha256": SCORE_SHA256},
            "harm_order_report": {"bytes": len(harm_raw), "sha256": HARM_SHA256},
            "design_sha256": assay.DESIGN_SHA256,
            "reconstructed_matrix_sha256": harm_order.MATRIX_SHA256,
        },
        "block_design": {
            "seeds": seeds,
            "ecologies_per_seed": environments,
            "regime_placements_per_ecology_seed": len(design["placements"]),
            "both_exit_arms_preserved_for_every_kept_placement": True,
            "founder_pairs_per_origin_per_seed": n_per_seed,
            "all_nonempty_retained_seed_subsets": 2 ** len(seeds) - 1,
        },
        "comparisons_neo_minus_other_for_exit_on_minus_off": comparisons,
        "scope": [
            "Read-only, post hoc re-scoring of the frozen synthetic execution; no worlds rerun and no change "
            "to the original design, score or retention rule.",
            "A deletion removes one entire seed across both ecologies, all six placements and both exit "
            "arms. The kept founder-by-placement-pair denominator per origin is 120 times kept seeds, "
            "and the two ecologies remain equally weighted.",
            "The primary contrast is the average of death and streak as in the original q=1/2 primary "
            "choice. The four other coordinates are final-tick death, ever-observed adjacent zero streak, "
            "their union, and their intersection. Negative is a lower relative exit contrast, not a "
            "within-arm or participant-level welfare statement.",
            "For each deletion count, enumerate all kept nonempty subsets. Rate extrema are attained; "
            "the interval between them need not be filled. Witnesses use the lexicographically smallest "
            "ascending vector of numeric deleted seed IDs among tied extremizers. First opposite sign "
            "is relative to the full-panel strict sign, undefined for a tied full panel. A full-panel tie "
            "is reported at zero deletions; an unattainable event is null.",
            "Subset counts are overlapping, not independent samples, out-of-sample outcomes, p-values, "
            "or probabilities for future seeds. No empirical, causal or regime-ranking inference.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new path (never overwritten)")
    args = parser.parse_args()
    output = execute._pretty(replay())
    if args.output is None:
        print(output.decode("utf-8"), end="")
    else:
        execute._write_new(args.output, output)


if __name__ == "__main__":
    main()
