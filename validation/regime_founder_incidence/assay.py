"""Measure incident harm in paired founders, and what arm margins alone identify."""

from collections import defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json

from validation.regime_deprivation_robustness import assay as prior

SOURCE = prior.SOURCE
SHA = "d3ba606b7774e8b199c8c1aea6a1aa9aeaad5214446920a93e78305e0232b533"
ENDPOINTS = {
    "either": (0, 1, 1, 1), "both": (0, 0, 0, 1),
    "death": (0, 0, 1, 1), "streak": (0, 1, 0, 1),
}
FIELDS = ("founders", "off", "on", "incident", "resolved", "incident_min", "incident_max")


def incidence(matrix, status):
    prior.changes(matrix)
    n = sum(map(sum, matrix))
    off = sum(c * status[i] for i, row in enumerate(matrix) for c in row)
    on = sum(c * status[j] for row in matrix for j, c in enumerate(row))
    incident = sum(c for i, row in enumerate(matrix) for j, c in enumerate(row)
                   if status[i] < status[j])
    resolved = sum(c for i, row in enumerate(matrix) for j, c in enumerate(row)
                   if status[i] > status[j])
    return n, off, on, incident, resolved, max(0, on - off), min(on, n - off)


def rollup(blocks, envs, role, endpoint):
    return dict(zip(FIELDS, map(sum, zip(*(blocks[e, role, endpoint] for e in envs))),
                    strict=True))


def contrast(neo, other):
    n = neo["founders"]
    if n != other["founders"]:
        raise ValueError("origin denominators must match")
    return {
        "observed_incident_gap": F(neo["incident"] - other["incident"], n),
        "incident_gap_min_without_matching": F(neo["incident_min"] - other["incident_max"], n),
        "incident_gap_max_without_matching": F(neo["incident_max"] - other["incident_min"], n),
        "observed_resolved_gap": F(neo["resolved"] - other["resolved"], n),
        "net_change_gap": F(neo["on"] - neo["off"] - other["on"] + other["off"], n),
    }


def build(data):
    digest = sha256(data).hexdigest()
    if digest != SHA:
        raise ValueError("expected pinned founder-deprivation report")
    source = json.loads(data)
    prior.blocks(source)
    blocks = defaultdict(lambda: [0] * len(FIELDS))
    for pair in source["pairs"]:
        for role, (endpoint, states) in product(prior.ROLES, ENDPOINTS.items()):
            target = blocks[pair["environment"], role, endpoint]
            for i, value in enumerate(incidence(pair["matrix_by_origin"][role], states)):
                target[i] += value
    rows, comparisons = {}, {}
    ecologies = {e: (e,) for e in prior.ENVIRONMENTS}
    ecologies["equal_ecology_mix"] = prior.ENVIRONMENTS
    for label, envs in ecologies.items():
        cells = {k: {r: rollup(blocks, envs, r, k) for r in prior.ROLES} for k in ENDPOINTS}
        rows[label] = cells
        comparisons[label] = {
            k: {r: contrast(v[prior.ROLES[0]], v[r]) for r in prior.ROLES[1:]}
            for k, v in cells.items()
        }
    return {
        "schema": "institutional-lab/regime-founder-incidence/v1",
        "parent_report_sha256": digest,
        "matched_pairs": len(source["pairs"]),
        "endpoint_status_masks": ENDPOINTS,
        "bound_scope": "arbitrary rematching within ecology, seed, placement and origin; one endpoint at a time",
        "rows": rows,
        "neo_minus_comparator": comparisons,
        "new_worlds": 0,
        "empirical_evidence": False,
    }


def main():
    print(json.dumps(build(SOURCE.read_bytes()), sort_keys=True, indent=2, default=str))


if __name__ == "__main__":
    main()
