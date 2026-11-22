"""Verify the binary completion endpoints and replay the factual arm."""

from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
from pathlib import Path

from validation.succession_near_cap.assay import NearChild
from validation.succession_open_age_match.assay import endpoint
from validation.v17_mechanisms.common_fixture import make_world


def check(r, prior):
    f = a = m = 0
    for row, old in zip(r["rows"], prior["rows"], strict=True):
        assert row["seed"] == old["seed"] and row["priority"]["pid"] == old["priority"][0]
        f += row["priority"]["end"] in ("DEATH", "DEPARTURE")
        v = row["same_age_non_child"]
        if v is None:
            m += 1
            assert old["branch"] is None
        else:
            assert old["branch"] == {"priority": row["priority"], "same_age_non_child": v}
            a += v["end"] in ("DEATH", "DEPARTURE")
    assert (f, a, m) == (r["factual_events"], r["observed_alternative_events"], r["unsupported"])
    possible = {f-a-sum(bits) for bits in product((0,1), repeat=m)}
    lo, hi = r["full_panel_numerator_bounds"]
    assert possible == set(range(lo, hi+1))


def raw_check(pair):
    row, old = pair
    seed = row["seed"]
    w, _ = make_world(seed, .5, exit_enabled=True, horizon=48, world_class=NearChild)
    w.mortality_seed, w.synthetic_deaths = seed, {}
    for _ in range(old["opening"] + 8):
        w.step()
    assert endpoint(w, old["group"], old["opening"], old["priority"][0]) == row["priority"]


if __name__ == "__main__":
    here = Path(__file__).parent
    r = json.loads((here / "report.json").read_text())
    prior = json.loads((here.parent / "succession_open_age_match/report.json").read_text())
    check(r, prior)
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(raw_check, zip(r["rows"], prior["rows"], strict=True)))
    print("All factual endpoints independently replayed; all 16,384 completions checked.")
