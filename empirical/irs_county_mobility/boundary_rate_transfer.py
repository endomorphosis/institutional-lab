"""Replay prior income rates at different county exit boundaries, given later counts."""

import argparse
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path

from empirical.irs_county_mobility.boundary_lattice import (
    DIRECTIONS, PANEL, SOURCE, SOURCE_SHA256, build_wave,
)

METHODS = ("direction", "county_direction")
SCOPES = ("fixed_exterior_only", "own_boundary")


def _rate(count, amount):
    if count <= 0:
        raise ValueError("prior rate requires positive known count")
    return Fraction(amount, count)


def _outside(wave, county, direction):
    record = wave["counties"][county]["outside_panel_only"][direction]
    return record["n1"], record["agi_kusd"]


def _net(flows):
    return flows["incoming"] - flows["outgoing"]


def _sign(value):
    return (value > 0) - (value < 0)


def _measure(prediction, actual):
    residual = {d: prediction[d] - actual[d] for d in DIRECTIONS}
    error = _net(residual)
    return {
        "gross_prediction_kusd": {d: str(prediction[d]) for d in DIRECTIONS},
        "net_prediction_kusd": str(_net(prediction)),
        "signed_net_error_kusd": str(error),
        "absolute_net_error_kusd": str(abs(error)),
        "gross_total_absolute_error_kusd": str(sum(map(abs, residual.values()))),
        "strict_wrong_net_sign": _sign(_net(prediction)) * _sign(_net(actual)) == -1,
    }


def _winners(measures, metric):
    best = min(Fraction(row[metric]) for row in measures.values())
    return [method for method, row in measures.items() if Fraction(row[metric]) == best]


def transfer(prior, later):
    """Compare two exterior models, adding identical prior-rate dyads to both."""
    # Validate all domestic/exterior/subset ledgers for both waves first.
    build_wave(prior, PANEL)
    observed = build_wave(later, PANEL)["subsets"]
    prior_edges = {(a, b): _rate(n, agi) for a, b, n, agi in prior["internal_cells"]}
    later_edges = {(a, b): n for a, b, n, _ in later["internal_cells"]}
    pooled = {}
    for d in DIRECTIONS:
        counts, amounts = zip(*(_outside(prior, a, d) for a in PANEL), strict=True)
        pooled[d] = _rate(sum(counts), sum(amounts))
    local = {(a, d): _rate(*_outside(prior, a, d)) for a in PANEL for d in DIRECTIONS}
    records = []
    for own_record in observed:
        members = own_record["members"]
        actual = {scope: {d: own_record[scope][d]["agi_kusd"] for d in DIRECTIONS}
                  for scope in SCOPES}
        cross_prediction = dict.fromkeys(DIRECTIONS, Fraction(0))
        for (a, b), count in later_edges.items():
            if (a in members) != (b in members):
                cross_prediction["incoming" if b in members else "outgoing"] += (
                    prior_edges[a, b] * count
                )
        predictions = {}
        for method in METHODS:
            out = {d: sum(_outside(later, a, d)[0] *
                          (pooled[d] if method == "direction" else local[a, d])
                          for a in members) for d in DIRECTIONS}
            predictions[method] = {
                SCOPES[0]: out,
                SCOPES[1]: {d: out[d] + cross_prediction[d] for d in DIRECTIONS},
            }
        by_scope = {}
        for scope in SCOPES:
            metrics = {m: _measure(predictions[m][scope], actual[scope]) for m in METHODS}
            by_scope[scope] = {
                "observed_gross_kusd": actual[scope],
                "observed_net_kusd": _net(actual[scope]),
                "methods": metrics,
                "lowest_absolute_net_error": _winners(metrics, "absolute_net_error_kusd"),
                "lowest_gross_total_error": _winners(metrics, "gross_total_absolute_error_kusd"),
            }
        records.append({
            "members": list(members),
            "cross_subset_net_error_kusd": str(
                _net(cross_prediction) - (_net(actual[SCOPES[1]]) - _net(actual[SCOPES[0]]))
            ),
            "scopes": by_scope,
        })
    return records


def replay(source=SOURCE):
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("county AGI donor SHA256 mismatch")
    donor = json.loads(raw)
    if (donor["schema"] != "institutional-lab/irs-county-agi-balance/v1"
            or donor["panel"] != PANEL):
        raise ValueError("unexpected county AGI donor")
    return {
        "schema": "institutional-lab/irs-county-boundary-rate-transfer/v1",
        "source_sha256": SOURCE_SHA256,
        "rate_wave": "2022-2023",
        "known_counts_wave": "2023-2024",
        "scope": "Conditional prediction of reported year-two AGI in nominal USD thousands, given "
                 "observed later matched-filing-unit counts. No mobility count or tax forecast.",
        "subsets": transfer(donor["waves"]["2022-2023"], donor["waves"]["2023-2024"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new path (never overwritten)")
    output = parser.parse_args().output
    payload = json.dumps(replay(), indent=2, sort_keys=True) + "\n"
    if output is None:
        print(payload, end="")
    else:
        with output.open("x") as handle:
            handle.write(payload)


if __name__ == "__main__":
    main()
