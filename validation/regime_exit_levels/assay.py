"""Pair published placement cells by ordered assignment, retaining levels and totals."""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "regime_placement_exit" / "report.json"
ROLES = ("neo_monarchy", "resident_vote", "hereditary")
SCOPES = (*ROLES, "all_sites")
METRICS = ("founder_meals", "founder_survivors", "resident_population")


def _site_metrics(cell, size, ticks):
    sites = cell["sites"]
    if ([s["site"] for s in sites] != [0, 1, 2]
            or [s["initial_regime"] for s in sites] != cell["placement"]):
        raise ValueError("Site-to-role alignment is invalid")
    origins = dict(cell["founders"])
    if (len(origins) != len(cell["founders"])
            or Counter(origins.values()) != {0: size, 1: size, 2: size}
            or any(s["founders"] != size for s in sites)):
        raise ValueError("Paired roles require the declared fixed cohort size")
    if any(type(s[m]) is not int or s[m] < 0 for m in METRICS for s in sites):
        raise ValueError("Outcomes must be nonnegative integers")
    if any(s["founder_meals"] > 2 * size * ticks or s["founder_survivors"] > size
           for s in sites):
        raise ValueError("Founder outcomes exceed the fixed cohort bound")
    return {m: {**{s["initial_regime"]: s[m] for s in sites},
                "all_sites": sum(s[m] for s in sites)} for m in METRICS}


def _summarize(rows):
    off = sum(x["off"] for x in rows)
    on = sum(x["on"] for x in rows)
    delta = [x["change"] for x in rows]
    n = len(rows)
    return dict(n=n, off_total=off, on_total=on, change_total=on-off,
                off_mean=str(Fraction(off, n)), on_mean=str(Fraction(on, n)),
                change_mean=str(Fraction(on-off, n)),
                negative=sum(x < 0 for x in delta), ties=delta.count(0),
                positive=sum(x > 0 for x in delta), min_change=min(delta), max_change=max(delta))


def analyze(source):
    if source["schema"] != "institutional-lab/regime-placement-exit-report/v1":
        raise ValueError("Unrecognized source schema")
    design = source["design"]
    envs = design["environments"]
    ticks = design["ticks"]
    size = design["settings"]["founders_per_group"]
    if (type(ticks) is not int or ticks <= 0 or type(size) is not int or size <= 0
            or not envs or not design["seeds"] or len(set(envs)) != len(envs)
            or "pooled" in envs or len(set(design["seeds"])) != len(design["seeds"])):
        raise ValueError("Invalid design dimensions")
    strata = set(product(envs, design["seeds"]))
    expected_cells = set(product(permutations(ROLES), (False, True)))
    pairs = []
    seen = set()
    for block in source["blocks"]:
        stratum = block["environment"], block["seed"]
        if stratum in seen or stratum not in strata:
            raise ValueError("Repeated or unexpected block")
        seen.add(stratum)
        index = {}
        for cell in block["cells"]:
            k = tuple(cell["placement"]), cell["exit_enabled"]
            if type(k[1]) is not bool or k in index or k not in expected_cells:
                raise ValueError("Repeated or unexpected assignment")
            index[k] = cell
        if set(index) != expected_cells:
            raise ValueError("Incomplete block")
        for placement in permutations(ROLES):
            a, b = (index[placement, gate] for gate in (False, True))
            if a["founders"] != b["founders"] or a["opening_sha256"] != b["opening_sha256"]:
                raise ValueError("Off/on pair is not matched at opening")
            off, on = (_site_metrics(c, size, ticks) for c in (a, b))
            outcomes = {m: {scope: dict(off=off[m][scope], on=on[m][scope],
                                       change=on[m][scope]-off[m][scope])
                            for scope in SCOPES} for m in METRICS}
            pairs.append(dict(environment=stratum[0], seed=stratum[1],
                              placement=list(placement), outcomes=outcomes))
    if seen != strata:
        raise ValueError("Incomplete environment-by-seed calendar")
    summaries = {}
    for label in [*envs, "pooled"]:
        rows = [p["outcomes"] for p in pairs if label in (p["environment"], "pooled")]
        summary = {m: {s: _summarize([r[m][s] for r in rows]) for s in SCOPES}
                   for m in METRICS}
        for m, by_scope in summary.items():
            neo, vote = (by_scope[r] for r in ROLES[:2])
            prior = source["summary"][label][m]
            for current, old in (("off", "exit_off"), ("on", "exit_on"),
                                 ("change", "interaction")):
                gap = Fraction(neo[f"{current}_mean"]) - Fraction(vote[f"{current}_mean"])
                if gap != Fraction(prior[old]["exact_mean"]):
                    raise ValueError(f"Role levels do not reconcile to prior gap: {label}, {m}, {old}")
        summaries[label] = summary
    return dict(schema="institutional-lab/regime-exit-levels/v1", pairs=pairs,
                ticks=ticks, founders_per_role=size, founders_per_world=3*size,
                summary=summaries, empirical_evidence=False)


if __name__ == "__main__":
    print(json.dumps(analyze(json.loads(SOURCE.read_text())), sort_keys=True, separators=(",", ":")))
