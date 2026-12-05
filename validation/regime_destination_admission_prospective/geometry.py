"""Partition fixed-total panel alive-away moderation by site geometry, without worlds."""

from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path

from . import score

HERE = Path(__file__).resolve().parent
TRACE_SHA = "42a3819f284efbc9563a9135f9766ead55b29abde468d326fc51334042266caa"
SCORE_SHA = "27d0d75a25069ed0cac4d7e9eea6ed97e1ca3f30939f47ab649df5e6cb0eea08"
RUNNER_SHA = "55f3f8d47d97f8e51490f904079d68cd617cc6ae5e80732e69c8ec60a6e819f4"
SCORER_SHA = "4cba048b511226d89cb70a266c0c13f534bc33f6e65e8d25b1a3151e42fe74f0"
PARTS = ("roomier_origin", "roomier_destination", "neither_roomier")
SETTINGS = ("paired_uniform", "concentrated")
UNIFORM = (32, 32, 32)


def endpoint_part(origin, closing, roomy):
    """Classify an endpoint, not an attempted route or ever-moved indicator."""
    if (type(origin) is not int or not 0 <= origin < 3
            or type(roomy) is not int or not 0 <= roomy < 3
            or (closing is not None and (type(closing) is not int or not 0 <= closing < 3))):
        raise ValueError("expected valid physical sites or a missing closing site")
    if closing is None or closing == origin:
        return None
    if origin == roomy:
        return PARTS[0]
    if closing == roomy:
        return PARTS[1]
    return PARTS[2]


def _split(founders, sites, placement, roomy):
    counts = {r: dict.fromkeys(PARTS, 0) for r in placement}
    for home, site in zip(founders.values(), sites, strict=True):
        end = None if site == "-" else int(site)
        part = endpoint_part(home, end, roomy)
        if part is not None:
            counts[placement[home]][part] += 1
    return counts


def _block_rows(block, design):
    roster = score.prior._founder_roster(block["opening_founders"], design["founders_per_opening_origin"])
    arms = {(tuple(a["placement"]), tuple(a["destination_admission_ceilings"]), a["exit_enabled"]): a
            for a in block["arms"]}
    for placement, (roomy, vector), gate in product(
        map(tuple, design["placements"]), enumerate(score.protocol.VECTORS[1:]), design["exit_enabled"],
    ):
        for setting, capacities in zip(SETTINGS, (UNIFORM, vector), strict=True):
            arm = arms[placement, capacities, gate]
            yield roomy, setting, gate, _split(roster, arm["ticks"][-1][2], placement, roomy)


def _scope(blocks, official, design):
    n = len(blocks) * len(design["placements"]) * design["founders_per_opening_origin"]
    counts = defaultdict(lambda: dict.fromkeys(PARTS, 0))
    sizes = defaultdict(int)
    roles = design["roles"]
    for block in blocks:
        for hot, setting, gate, split in _block_rows(block, design):
            sizes[hot, setting, gate] += 1
            for role, values in split.items():
                for part, value in values.items():
                    counts[hot, setting, gate, role][part] += value
    if (n != official["opening_founders_per_regime_per_vector_exit_arm"]
            or any(v * design["founders_per_opening_origin"] != n for v in sizes.values()) or len(sizes) != 12):
        raise ValueError("rotation pairing or founder denominator differs from Run 412")
    original = {(tuple(a["destination_admission_ceilings"]), a["exit_enabled"]): a for a in official["absolute_arms"]}
    arms = []
    for hot, setting, gate in product(range(3), SETTINGS, design["exit_enabled"]):
        vector = UNIFORM if setting == SETTINGS[0] else score.protocol.VECTORS[hot + 1]
        by_role = {r: counts[hot, setting, gate, r] for r in roles}
        for r, row in by_role.items():
            if sum(row.values()) != original[vector, gate]["founder_totals_by_opening_regime"][r][score.PRIMARY]:
                raise ValueError("partition does not recover published alive-away counts")
        arms.append(dict(roomier_site_or_uniform_label=hot, arm=setting, exit_enabled=gate,
                         vector=list(vector), counts_by_opening_role=by_role))

    # Relabeling the uniform arm rotates each fixed away outcome exactly once through each class.
    for gate, role, part in product(design["exit_enabled"], roles, PARTS):
        expected = original[UNIFORM, gate]["founder_totals_by_opening_regime"][role][score.PRIMARY]
        if sum(counts[h, SETTINGS[0], gate, role][part] for h in range(3)) != expected:
            raise ValueError("uniform rotation labels fail the one-of-each identity")

    def gate_delta(h, s, role, k):
        return counts[h, s, True, role][k] - counts[h, s, False, role][k]

    def role_delta(h, role, k):
        return gate_delta(h, SETTINGS[1], role, k) - gate_delta(h, SETTINGS[0], role, k)

    neo, *comparators = roles
    checks = {}
    for comp in comparators:
        by_label = [{k: Fraction(role_delta(h, neo, k) - role_delta(h, comp, k), n) for k in PARTS}
                    for h in range(3)]
        comp_official = official["per_comparator"][comp][score.PRIMARY]
        effects = [Fraction(r["effect"]["exact"]) for r in comp_official["neo_minus_comparator_exit_effect_by_vector"]]
        if [sum(row.values()) for row in by_label] != [x - effects[0] for x in effects[1:]]:
            raise ValueError("per-rotation effects do not reconcile to published comparison")
        mean = {k: sum(row[k] for row in by_label) / 3 for k in PARTS}
        total = sum(mean.values())
        if total != Fraction(comp_official["mean_rotations_minus_uniform"]["exact"]):
            raise ValueError("averaged contributions do not recover the frozen contrast")
        checks[comp] = dict(
            per_rotation=[{k: str(v) for k, v in row.items()} for row in by_label],
            mean_contributions={k: str(v) for k, v in mean.items()}, total=str(total),
        )

    return dict(founders_per_role_vector_gate=n, arms=arms, by_comparator=checks)


def assess(data, retained_score):
    if sha256(data).hexdigest() != TRACE_SHA or sha256(retained_score).hexdigest() != SCORE_SHA:
        raise ValueError("requires exact retained Run 412 trace and score")
    if sha256(Path(score.__file__).read_bytes()).hexdigest() != SCORER_SHA:
        raise ValueError("Run 412 scorer differs from its reviewed source")
    official = score.score_trace(data, RUNNER_SHA, SCORER_SHA)
    if score.base._pretty(official) != score.prior._unpack(retained_score):
        raise ValueError("the replay disagrees with the published score receipt")
    design = score._design()
    raw = score.base.parse(score.prior._unpack(data))["blocks"]
    return {
        "schema": "institutional-lab/receiving-site-endpoint-geometry/v1",
        "trace_sha256": TRACE_SHA, "score_sha256": SCORE_SHA, "classes": list(PARTS),
        "pooled": _scope(raw, official["pooled"], design),
        "by_ecology": {e: _scope([b for b in raw if b["environment"] == e], ref, design)
                       for e, ref in official["by_ecology"].items()},
        "by_ecology_seed_block": [
            dict(environment=b["environment"], seed=b["seed"], **_scope([b], ref, design))
            for b, ref in zip(raw, official["by_ecology_seed_block"], strict=True)
        ],
        "limits": [
            "Post-hoc reconciliation of already published simulated founder endpoints; no new worlds.",
            "A distinct closing site is not a first or direct crossing; dead founders are not classified.",
            "Uniform labels are paired analytical classifications, not extra worlds or treatments.",
            "Class contributions use all opening founders, not selected endpoints or exposed-site subgroups.",
            "Decomposition is not causal mediation, welfare, empirical calibration or a regime ranking.",
        ],
    }


if __name__ == "__main__":
    result = assess((HERE / "execution_trace.json.gz").read_bytes(), (HERE / "score_report.json.gz").read_bytes())
    print(score.base._pretty(result).decode("utf-8"), end="")
