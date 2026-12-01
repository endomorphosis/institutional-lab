"""Count and year-2 AGI ledgers for two frozen IRS matched-return county waves."""

import argparse
import csv
from fractions import Fraction
import hashlib
from io import StringIO
import json
from pathlib import Path

from empirical.irs_county_mobility.benchmark import DESIGN, DOMESTIC_TOTAL
from empirical.irs_county_mobility.holdout import SOURCE

METRICS = ("n1", "agi_kusd")
WAVES = ("2022-2023", "2023-2024")


def add(*pairs):
    return tuple(sum(p[i] for p in pairs) for i in range(2))


def subtract(a, b):
    return (a[0] - b[0], a[1] - b[1])


def read_rows(data, direction, panel):
    """Require the same published support in N1 and AGI; never fill missing cells."""
    first, second = {"outflow": (1, 2), "inflow": (2, 1)}[direction]
    fields = [f"y{year}_{field}fips" for year in (first, second) for field in ("state", "county")]
    reader = csv.DictReader(StringIO(data.removeprefix(b"\xef\xbb\xbf").decode("latin-1"), newline=""))
    header = reader.fieldnames
    if (header is None or header[:4] != fields or len(set(header)) != len(header)
            or not {"n1", "agi"}.issubset(header)):
        raise ValueError(f"Unexpected {direction} layout")
    rows = {}
    for row in reader:
        focus = row[fields[0]] + row[fields[1]]
        partner = row[fields[2]] + row[fields[3]]
        if focus not in panel or (partner not in panel and partner != DOMESTIC_TOTAL):
            continue
        key = (focus, partner) if direction == "outflow" else (partner, focus)
        if key in rows:
            raise ValueError(f"Duplicate {direction} row {key}")
        pair = (int(row["n1"]), int(row["agi"]))
        if pair[0] < 20 or pair[1] == -1:
            raise ValueError(f"Required {direction} row missing or potentially suppressed: {key}")
        rows[key] = pair
    return rows


def balance(incoming, outgoing):
    n_in, agi_in = incoming
    n_out, agi_out = outgoing
    if n_in <= 0 or n_out <= 0:
        raise ValueError("Both directions need positive filing-unit counts for decomposition")
    mean_in, mean_out = Fraction(agi_in, n_in), Fraction(agi_out, n_out)
    count, agi = subtract(incoming, outgoing)
    volume = count * (mean_in + mean_out) / 2
    composition = Fraction(n_in + n_out, 2) * (mean_in - mean_out)
    return {
        "incoming": dict(zip(METRICS, incoming)),
        "outgoing": dict(zip(METRICS, outgoing)),
        "net": dict(zip(METRICS, (count, agi))),
        "opposite_net_signs": count * agi < 0,
        "mean_incoming_kusd_per_return": str(mean_in),
        "mean_outgoing_kusd_per_return": str(mean_out),
        "volume_kusd_at_midpoint_mean": str(volume),
        "composition_kusd_at_midpoint_count": str(composition),
    }


def ledger(outflow, inflow, panel):
    cell_keys = {(a, b) for a in panel for b in panel}
    if (set(outflow) != cell_keys | {(a, DOMESTIC_TOTAL) for a in panel}
            or set(inflow) != cell_keys | {(DOMESTIC_TOTAL, a) for a in panel}):
        raise ValueError("Incomplete required county coverage")
    if any(outflow[k] != inflow[k] for k in cell_keys):
        raise ValueError("Directional duplicates disagree in N1 or AGI")
    counties, external_in, external_out = {}, {}, {}
    for a in sorted(panel):
        internal_in = add(*(inflow[b, a] for b in panel if a != b))
        internal_out = add(*(outflow[a, b] for b in panel if a != b))
        total_in, total_out = inflow[DOMESTIC_TOTAL, a], outflow[a, DOMESTIC_TOTAL]
        external_in[a] = subtract(total_in, internal_in)
        external_out[a] = subtract(total_out, internal_out)
        counties[a] = {
            "all_domestic_movers": balance(total_in, total_out),
            "outside_panel_only": balance(external_in[a], external_out[a]),
        }

    # A directed internal cell carries the same year-2 AGI into one county and
    # out of the other. Compute the boundary balance independently of county nets.
    panel_balance = balance(add(*external_in.values()), add(*external_out.values()))
    if tuple(panel_balance["net"][k] for k in METRICS) != add(
            *(tuple(c["all_domestic_movers"]["net"][k] for k in METRICS) for c in counties.values())):
        raise ValueError("Panel boundary balance does not reconcile with county balances")

    return {
        "counties": counties,
        "panel_boundary": panel_balance,
        "internal_cells": [
            [a, b, *outflow[a, b]] for a, b in sorted(cell_keys) if a != b
        ],
    }


def extract(out_path, in_path, panel, sources):
    inputs = {name: path.read_bytes() for name, path in
              (("outflow", out_path), ("inflow", in_path))}
    if any(hashlib.sha256(data).hexdigest() != sources[name]["sha256"]
           for name, data in inputs.items()):
        raise ValueError("Input source checksum mismatch")
    rows = {name: read_rows(data, name, panel) for name, data in inputs.items()}
    return {"sources": sources, **ledger(rows["outflow"], rows["inflow"], panel)}


def transfer(reference, target):
    """Condition on observed exterior volumes; carry only prior-wave rates forward."""
    source, observed = reference["counties"], target["counties"]
    if set(source) != set(observed):
        raise ValueError("County panels differ")
    keys = ("incoming", "outgoing")

    def rate(cells):
        n = sum(c["n1"] for c in cells)
        if n <= 0:
            raise ValueError("Pooled rate requires positive observed support")
        return Fraction(sum(c["agi_kusd"] for c in cells), n)

    inputs = {a: source[a]["outside_panel_only"] for a in source}
    common = rate([c[k] for c in inputs.values() for k in keys])
    directional = {k: rate([c[k] for c in inputs.values()]) for k in keys}
    choices = {
        "pooled": lambda _, k: common,
        "direction_only": lambda _, k: directional[k],
        "county_by_direction": lambda a, k: rate([inputs[a][k]]),
    }
    result = {}
    for name, rule in choices.items():
        forecasts, gross_error, observed_count = {}, 0, 0
        for a, county in sorted(observed.items()):
            c = county["outside_panel_only"]
            means = {k: rule(a, k) for k in keys}
            pred = {k: c[k]["n1"] * means[k] for k in keys}
            observed_count += sum(c[k]["n1"] for k in keys)
            gross_error += sum(abs(pred[k] - c[k]["agi_kusd"]) for k in keys)
            forecasts[a] = {
                "rates_kusd_per_return": {k: str(means[k]) for k in keys},
                "predicted_directional_agi_kusd": {k: str(pred[k]) for k in keys},
                "predicted_net_agi_kusd": str(pred["incoming"] - pred["outgoing"]),
            }
        panel_net = sum(Fraction(x["predicted_net_agi_kusd"]) for x in forecasts.values())
        result[name] = {
            "county": forecasts,
            "panel_net_agi_kusd": str(panel_net),
            "panel_net_absolute_error_kusd": str(abs(panel_net - target["panel_boundary"]["net"]["agi_kusd"])),
            "gross_absolute_error_kusd_per_observed_return": str(Fraction(gross_error, observed_count)),
        }
    return {
        "reference_wave": WAVES[0],
        "evaluation_wave": WAVES[1],
        "condition": "actual evaluation-wave outside-panel N1 in each direction and county",
        "rules": result,
    }


def report(outflow2223, inflow2223, outflow2324, inflow2324):
    design = json.loads(DESIGN.read_text())
    panel = design["panel"]
    waves = {
        WAVES[0]: extract(outflow2223, inflow2223, panel, design["sources_2022_2023"]),
        WAVES[1]: extract(outflow2324, inflow2324, panel, SOURCE),
    }
    return {
        "schema": "institutional-lab/irs-county-agi-balance/v1",
        "evidence": "retrospective published domestic county endpoint accounting; not a fitted model",
        "agi_unit": "nominal thousands of dollars, year-2 return",
        "panel": panel,
        "internal_cell_columns": ["origin", "destination", *METRICS],
        "waves": waves,
        "conditional_transfer": transfer(waves[WAVES[0]], waves[WAVES[1]]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("outflow2223", "inflow2223", "outflow2324", "inflow2324"):
        parser.add_argument(name, type=Path)
    print(json.dumps(report(**vars(parser.parse_args())), indent=2, sort_keys=True))
