"""Retrospective whole-seed probability scoring from retained risk-set counts."""
from fractions import Fraction as F
from hashlib import sha256
from itertools import permutations, product
import json
from pathlib import Path
import re


SOURCE = Path(__file__).resolve().parent.parent / "regime_migration_risk_set" / "report.json"
SEEDS = (896, 897, 898, 899)
DESIGN = "34738fde4bdfeeb44d612392bca382600ce538edd51966411c25ca77ad988a5c"
TARGETS = {
    "regime_crossing_incidence": ("test_seeds", tuple(range(900, 904))),
    "regime_crossing_timing": ("seeds", tuple(range(904, 908))),
}
ENVIRONMENTS = ("abundant", "constrained")
LANDMARKS = ("2", "3")
ROLES = ("neo_monarchy", "resident_vote", "hereditary")
CLASSES = ("cross_first_option", "cross_second_option", "death_before_cross", "alive_without_cross")
MASSES = ("fixed", "pooled", "by_landmark", "by_environment_landmark")
METHODS = ("neutral", "refreshed_screened")
TILT = ("hit", "miss", "noncross")
MASS_CLASSES = ("crossing", "death_before_cross", "alive_without_cross")
FIXED = (F(1, 4), F(1, 8), F(5, 8))


def cells(source, panel="regime_migration_risk_set"):
    seed_field, seeds = TARGETS.get(panel, ("seeds", SEEDS))
    if (source["schema"] != "institutional-lab/" + panel.replace("_", "-") + "/v1"
            or tuple(source[seed_field]) != seeds or tuple(map(str, source["landmarks"])) != LANDMARKS
            or source.get("followup_inclusive_ticks", 2) != 2 or source["worlds"] != 48
            or source["design_sha256"] != DESIGN):
        raise ValueError("unexpected parent study frame")
    seen = set()
    result = []
    for row in source["cells"]:
        env, seed, placement = row["environment"], row["seed"], tuple(row["placement"])
        k = (env, seed, placement)
        if (env not in ENVIRONMENTS or seed not in seeds or placement not in set(permutations(ROLES))
                or k in seen or not re.fullmatch(r"[a-f0-9]{64}", row["trace_sha256"])
                or set(row["rows"]) != set(LANDMARKS)):
            raise ValueError("invalid or repeated world")
        seen.add(k)
        for landmark in LANDMARKS:
            r = row["rows"][landmark]
            if set(r["outcomes"]) != set(CLASSES) or set(r["tilts"]["refreshed_screened"]) != set(TILT):
                raise ValueError("unexpected outcome or direction classes")
            n = tuple(r["outcomes"][k] for k in CLASSES)
            tilts = tuple(r["tilts"]["refreshed_screened"][k] for k in TILT)
            if (any(type(v) is not int or v < 0 for v in (*n, *tilts))
                    or tilts[0] + tilts[1] > n[0] + n[1] or tilts[2] > n[2] + n[3]):
                raise ValueError("direction occurrences outside the risk set")
            result.append((env, seed, landmark, n, tilts))
    if seen != set(product(ENVIRONMENTS, seeds, permutations(ROLES))):
        raise ValueError("incomplete matched design")
    return result


def metrics(n, tilts, mass):
    cross, death, stay = mass
    p = (cross / 2, cross / 2, death, stay)
    total = sum(n)
    base = total * (1 + sum(v*v for v in p)) - 2 * sum(pj*nj for pj, nj in zip(p, n))
    h, m, a = tilts
    difference = (h + m + a) * cross**2 / 8 + (m - h) * cross / 2

    def binary(k, predicted):
        return k * (1 - predicted)**2 + (total - k) * predicted**2

    return (base, base + difference, binary(n[0] + n[1], cross), binary(n[2], death))


def train(rows, held, basis, env, landmark):
    if basis == "fixed":
        return None, FIXED
    counts = [0, 0, 0]
    for e, seed, t, n, _ in rows:
        if seed == held:
            continue
        if basis != "pooled" and t != landmark:
            continue
        if basis == "by_environment_landmark" and e != env:
            continue
        for j, value in enumerate((n[0] + n[1], n[2], n[3])):
            counts[j] += value
    return counts, tuple(F(n + 1, sum(counts) + 3) for n in counts)


def evaluate(rows, training_rows, seeds):
    folds = []
    names = (*METHODS, "crossing_binary", "death_before_cross_binary")
    numerators = {basis: [F(0)] * 4 for basis in MASSES}
    equal_seed = {basis: [F(0)] * 4 for basis in MASSES}
    total_exposure = 0

    def losses(v, exposure):
        return {name: str(a / exposure) if exposure else None
                for name, a in zip(names, v, strict=True)}

    for held in seeds:
        scores = {basis: [F(0)] * 4 for basis in MASSES}
        exposures = 0
        strata = []
        for env, t in product(ENVIRONMENTS, LANDMARKS):
            selected = [(n, ts) for e, s, lt, n, ts in rows if (e, s, lt) == (env, held, t)]
            n = tuple(map(sum, zip(*(n for n, _ in selected), strict=True)))
            ts = tuple(map(sum, zip(*(a for _, a in selected), strict=True)))
            size = sum(n)
            exposures += size
            forecasts = {}
            for basis in MASSES:
                counts, mass = train(training_rows, held, basis, env, t)
                vals = metrics(n, ts, mass)
                forecasts[basis] = dict(
                    training_counts=dict(zip(MASS_CLASSES, counts, strict=True)) if counts is not None else None,
                    mass=dict(zip(MASS_CLASSES, map(str, mass), strict=True)),
                    losses=losses(vals, size),
                )
                scores[basis] = [a+b for a, b in zip(scores[basis], vals, strict=True)]
            strata.append(dict(environment=env, landmark=int(t), outcomes=dict(zip(CLASSES, n)),
                               tilt_counts=dict(zip(TILT, ts)), forecasts=forecasts))
        if not exposures:
            raise ValueError("no held-seed risk exposures")
        total_exposure += exposures
        for basis in MASSES:
            numerators[basis] = [a+b for a, b in zip(numerators[basis], scores[basis], strict=True)]
            equal_seed[basis] = [a+b/exposures for a, b in zip(equal_seed[basis], scores[basis], strict=True)]
        folds.append(dict(held_out_seed=held, exposures=exposures, strata=strata,
                          pooled_losses={basis: losses(scores[basis], exposures) for basis in MASSES}))
    return dict(exposures=total_exposure,
                pooled_losses={basis: losses(numerators[basis], total_exposure) for basis in MASSES},
                equal_seed_losses={basis: losses(equal_seed[basis], len(seeds)) for basis in MASSES},
                folds=folds)


def build(source, digest, targets=None):
    training_rows = cells(source)
    out = dict(schema="institutional-lab/regime-risk-mass/v1", development_sha256=digest,
               empirical_evidence=False, status="retrospective scoring of retained synthetic counts",
               **evaluate(training_rows, training_rows, SEEDS))
    if targets is not None:
        if set(targets) != set(TARGETS):
            raise ValueError("incomplete target panel set")
        incidence = targets["regime_crossing_incidence"][0]
        timing = targets["regime_crossing_timing"][0]
        if (incidence["development_sha256"] != digest or tuple(incidence["training_seeds"]) != SEEDS
                or timing["prior_forecast_sha256"] != incidence["forecast_sha256"]):
            raise ValueError("target report lineage disagrees")
        out["retained_targets"] = {
            name: dict(report_sha256=target_hash, **evaluate(cells(target, name), training_rows, TARGETS[name][1]))
            for name, (target, target_hash) in targets.items()
        }
    return out


def load_panel(path):
    data = path.read_bytes()
    return json.loads(data), sha256(data).hexdigest()


def main():
    targets = {name: load_panel(SOURCE.parent.parent / name / "report.json") for name in TARGETS}
    print(json.dumps(build(*load_panel(SOURCE), targets), sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()
