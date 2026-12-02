"""Transport county AGI rates under frozen and progressively revealed counts."""

from fractions import Fraction as F
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

SOURCE = Path(__file__).with_name("agi_balance.json")
SHA = "0fa14cff99e925bcbbc93cdec41847fabe67f151bcfb199d7c8cd61f3b0377fc"
DIRECTIONS = ("incoming", "outgoing")


def gross_counts(cells, keys):
    return sum(cells[k]["n1"] for k in keys)


def rate(cells, keys):
    keys = tuple(keys)
    return F(sum(cells[k]["agi_kusd"] for k in keys), gross_counts(cells, keys))


def count_policies(old, new, keys):
    by_dir = {d: [k for k in keys if k[1] == d] for d in DIRECTIONS}
    total_factor = F(gross_counts(new, keys), gross_counts(old, keys))
    dir_factors = {d: F(gross_counts(new, kk), gross_counts(old, kk)) for d, kk in by_dir.items()}
    return {
        "frozen": {k: F(old[k]["n1"]) for k in keys},
        "observed_gross_total_only": {k: old[k]["n1"] * total_factor for k in keys},
        "observed_direction_totals": {k: old[k]["n1"] * dir_factors[k[1]] for k in keys},
        "observed_county_direction_counts": {k: F(new[k]["n1"]) for k in keys},
    }


def scores(counts, rates, target, keys):
    p = {k: counts[k] * rates[k] for k in keys}
    sums = {d: sum(p[k] for k in keys if k[1] == d) for d in DIRECTIONS}
    net = sums["incoming"] - sums["outgoing"]
    cells = {d: sum(target[k]["agi_kusd"] for k in keys if k[1] == d) for d in DIRECTIONS}
    net_error = net - cells["incoming"] + cells["outgoing"]
    gross_error = sum(abs(p[k] - target[k]["agi_kusd"]) for k in keys)
    return {
        "predicted_panel_direction_agi_kusd": sums,
        "predicted_panel_net_agi_kusd": net,
        "panel_net_absolute_error_kusd": abs(net_error),
        "gross_absolute_error_kusd_per_observed_return": gross_error / gross_counts(target, keys),
    }


def build(data):
    digest = sha256(data).hexdigest()
    if digest != SHA:
        raise ValueError("expected pinned county AGI ledger")
    src = json.loads(data)
    train, held = (src["waves"][w]["counties"] for w in ("2022-2023", "2023-2024"))
    keys = list(product(sorted(train), DIRECTIONS))
    old, new = ({(c, d): panel[c]["outside_panel_only"][d] for c, d in keys}
                for panel in (train, held))
    if any(v["n1"] <= 0 for cells in (old, new) for v in cells.values()):
        raise ValueError("outside volumes must be positive")
    split = {d: rate(old, (k for k in keys if k[1] == d)) for d in DIRECTIONS}
    policy_rates = {
        "pooled": dict.fromkeys(keys, rate(old, keys)),
        "direction_only": {k: split[k[1]] for k in keys},
        "county_by_direction": {k: rate(old, (k,)) for k in keys},
    }
    counts = count_policies(old, new, keys)
    result = {
        label: {
            "county_direction_counts": {"/".join(k): weights[k] for k in keys},
            "forecast": label == "frozen",
            "rules": {name: scores(weights, r, new, keys) for name, r in policy_rates.items()},
        }
        for label, weights in counts.items()
    }
    return {
        "schema": "institutional-lab/irs-county-volume-bridge/v1",
        "parent_report_sha256": digest,
        "scope": "Retrospective comparison of frozen-count forecast and observed-volume diagnostics",
        "reference_wave": "2022-2023", "evaluation_wave": "2023-2024",
        "observed_exterior_panel_net_agi_kusd": src["waves"]["2023-2024"]["panel_boundary"]["net"]["agi_kusd"],
        "count_policies": result,
    }


if __name__ == "__main__":
    print(json.dumps(build(SOURCE.read_bytes()), default=str, sort_keys=True, indent=2))
