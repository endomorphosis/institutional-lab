"""Sensitivity of a fixed bonus pool to applying its zero floor by town label."""

import json
from collections import defaultdict
from fractions import Fraction as F

from empirical.borrowit_ct.audit import EXTRACT_SHA256, POOL, SOURCE, load
from empirical.borrowit_ct.marginal import weights


def displayed_label(endpoint):
    label, separator, library = endpoint.partition(" - ")
    if not separator or not label or not library:
        raise ValueError(f"missing displayed town or library label: {endpoint!r}")
    return label


def reprice(rows):
    groups = defaultdict(list)
    for name, (gross, net) in rows.items():
        groups[displayed_label(name)].append((gross, net))
    gross_total = sum(g for g, _ in rows.values())
    if gross_total <= 0:
        raise ValueError("positive gross total required")
    before = {t: sum(max(0, n) for _, n in members) for t, members in groups.items()}
    signed = {t: sum(n for _, n in members) for t, members in groups.items()}
    after = {t: max(0, n) for t, n in signed.items()}
    total_before, total_after = sum(before.values()), sum(after.values())
    if total_after <= 0:
        raise ValueError("positive grouped bonus weight required")
    result = {}
    for label, members in sorted(groups.items()):
        bonus_before = F(POOL * before[label], total_before)
        bonus_after = F(POOL * after[label], total_after)
        base_before = sum(F(POOL * gross, gross_total) for gross, _ in members)
        base_after = F(POOL * sum(gross for gross, _ in members), gross_total)
        result[label] = {
            "library_rows": len(members),
            "signed_net": signed[label],
            "row_floor_bonus_weight": before[label],
            "group_floor_bonus_weight": after[label],
            "weight_removed": before[label] - after[label],
            "bonus_change_cents": bonus_after - bonus_before,
            "base_change_cents": base_after - base_before,
        }
    return result


def _summary(g):
    deltas = [v["bonus_change_cents"] for v in g.values()]
    return {
        "labels": len(g),
        "multi_row_labels": sum(v["library_rows"] > 1 for v in g.values()),
        "row_floor_bonus_weight": sum(v["row_floor_bonus_weight"] for v in g.values()),
        "group_floor_bonus_weight": sum(v["group_floor_bonus_weight"] for v in g.values()),
        "weight_removed": sum(v["weight_removed"] for v in g.values()),
        "labels_losing_bonus": sum(d < 0 for d in deltas),
        "labels_gaining_bonus": sum(d > 0 for d in deltas),
        "labels_unchanged": sum(d == 0 for d in deltas),
        "bonus_cents_shifted": sum(d for d in deltas if d > 0),
        "base_changed_labels": sum(v["base_change_cents"] != 0 for v in g.values()),
        "bonus_pool_conservation_residual_cents": sum(deltas),
        "labels_with_weight_removed": {k: v for k, v in g.items() if v["weight_removed"] > 0},
        "example_no_weight_change": {k: g[k] for k in ("Darien", "Waterbury")},
    }


def report():
    rows = load()
    return {
        "scope": "Counterfactual grouping by the published prefix, not legal town or library consolidation.",
        "source": SOURCE,
        "source_projection_sha256": EXTRACT_SHA256,
        "library_rows": len(rows),
        "per_pool_cents": POOL,
        "raw_gross_and_recomputed_net": _summary(reprice(weights(rows, False))),
        "one_row_reconciliation_sensitivity": _summary(reprice(weights(rows, True))),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True, default=str))
