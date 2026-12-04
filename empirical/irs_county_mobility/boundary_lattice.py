"""Exact boundary accounting across the seven nonempty subsets of a fixed county panel."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from empirical.irs_county_mobility.agi_balance import METRICS, WAVES, add, subtract

SOURCE = Path(__file__).with_name("agi_balance.json")
SOURCE_SHA256 = "0fa14cff99e925bcbbc93cdec41847fabe67f151bcfb199d7c8cd61f3b0377fc"
PANEL = {
    "41051": "Multnomah County, OR",
    "41067": "Washington County, OR",
    "53011": "Clark County, WA",
}
DIRECTIONS = ("incoming", "outgoing")


def _read_pair(values):
    if set(values) != set(METRICS) or any(type(values[metric]) is not int for metric in METRICS):
        raise ValueError("expected exactly two integer measures, N1 and AGI")
    return tuple(values[key] for key in METRICS)


def _pair_record(pair):
    return dict(zip(METRICS, pair, strict=True))


def _sign(n):
    return "positive" if n > 0 else "negative" if n < 0 else "zero"


def _flow_record(flows):
    net = subtract(flows["incoming"], flows["outgoing"])
    return {
        **{direction: _pair_record(flows[direction]) for direction in DIRECTIONS},
        "net_incoming_minus_outgoing": _pair_record(net),
        "net_sign": dict(zip(METRICS, map(_sign, net), strict=True)),
        "strictly_opposed_n1_agi_net_signs": net[0] * net[1] < 0,
    }


def _flows(row):
    out = {direction: _read_pair(row[direction]) for direction in DIRECTIONS}
    if any(pair[0] < 0 for pair in out.values()) or _read_pair(row["net"]) != subtract(
        out["incoming"], out["outgoing"]
    ):
        raise ValueError("published margins or nets do not reconcile")
    return out


def build_wave(wave, panel):
    """Compute both exterior definitions and verify the direct/subtractive forms agree."""
    panel = tuple(sorted(panel))
    if len(panel) != 3 or len(set(panel)) != 3 or set(wave["counties"]) != set(panel):
        raise ValueError("expected a complete fixed three-county panel")
    cells = {}
    for origin, destination, n1, agi in wave["internal_cells"]:
        if ((origin, destination) in cells or origin not in panel or destination not in panel
                or origin == destination or type(n1) is not int or n1 < 0 or type(agi) is not int):
            raise ValueError("invalid directed internal mover cell")
        cells[origin, destination] = (n1, agi)
    if cells.keys() != {(a, b) for a in panel for b in panel if a != b}:
        raise ValueError("missing required directed mover cell")
    published = {a: _flows(row["all_domestic_movers"]) for a, row in wave["counties"].items()}
    fixed_exterior = {a: _flows(row["outside_panel_only"]) for a, row in wave["counties"].items()}
    full_boundary = _flows(wave["panel_boundary"])
    results = []
    for length in range(1, len(panel) + 1):
        for members in combinations(panel, length):
            inside = set(members)
            internal = [(a, b) for a, b in sorted(cells) if a in inside and b in inside]
            within_total = add(*(cells[k] for k in internal))
            domestic = {direction: add(*(published[a][direction] for a in members))
                        for direction in DIRECTIONS}
            own = {direction: subtract(domestic[direction], within_total) for direction in DIRECTIONS}
            fixed = {direction: add(*(fixed_exterior[a][direction] for a in members))
                     for direction in DIRECTIONS}

            included = {
                "incoming": [(a, b) for a, b in sorted(cells) if a not in inside and b in inside],
                "outgoing": [(a, b) for a, b in sorted(cells) if a in inside and b not in inside],
            }
            inside_panel_cross = {d: add(*(cells[k] for k in included[d])) for d in DIRECTIONS}
            direct = {d: add(fixed[d], inside_panel_cross[d]) for d in DIRECTIONS}
            published_net = add(*(subtract(published[a]["incoming"], published[a]["outgoing"])
                                  for a in members))
            own_net = subtract(own["incoming"], own["outgoing"])
            if own != direct or own_net != published_net or any(pair[0] < 0 for pair in own.values()):
                raise ValueError("own-boundary gross or net bridge does not reconcile")
            if length == len(panel) and (own != fixed or own != full_boundary):
                raise ValueError("full own boundary must equal the existing fixed panel boundary")
            fixed_net = subtract(fixed["incoming"], fixed["outgoing"])
            results.append({
                "members": list(members),
                "excluded_panel_members": [a for a in panel if a not in inside],
                "published_member_domestic_sum": _flow_record(domestic),
                "internal_directed_cells_removed_from_both_gross_totals": [list(k) for k in internal],
                "internal_total_removed_from_each_direction": _pair_record(within_total),
                "own_boundary": _flow_record(own),
                "fixed_exterior_only": _flow_record(fixed),
                "own_minus_fixed_bridge_via_excluded_panel_members": {
                    **_flow_record(inside_panel_cross),
                    "directed_cells": {d: [list(k) for k in included[d]] for d in DIRECTIONS},
                },
                "strict_own_vs_fixed_sign_reversal": dict(zip(
                    METRICS, (a * b < 0 for a, b in zip(own_net, fixed_net, strict=True)), strict=True
                )),
            })
    return {
        "subsets": results,
        "summary": {
            "subset_count": len(results),
            "strict_own_vs_fixed_sign_reversals": {
                metric: [row["members"] for row in results if row["strict_own_vs_fixed_sign_reversal"][metric]]
                for metric in METRICS
            },
            "strictly_opposed_n1_agi_net_signs": {
                scope: [row["members"] for row in results if row[scope]["strictly_opposed_n1_agi_net_signs"]]
                for scope in ("own_boundary", "fixed_exterior_only")
            },
        },
    }


def replay(source=SOURCE):
    raw = source.read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("AGI balance donor SHA256 mismatch")
    data = json.loads(raw)
    if (data["schema"] != "institutional-lab/irs-county-agi-balance/v1" or data["panel"] != PANEL
            or data["internal_cell_columns"] != ["origin", "destination", *METRICS]
            or set(data["waves"]) != set(WAVES)):
        raise ValueError("unexpected pinned donor schema or support")
    return {
        "schema": "institutional-lab/irs-county-domestic-boundary-lattice/v1",
        "source": {"path": "empirical/irs_county_mobility/agi_balance.json",
                   "sha256": SOURCE_SHA256, "bytes": len(raw)},
        "panel": PANEL,
        "units": {
            "n1": "matched tax returns (filing units), not persons",
            "agi_kusd": data["agi_unit"],
        },
        "scope": [
            "Retrospective accounting of published domestic county movers, with a fixed three-county "
            "frame and all seven nonempty member sets. Incoming minus outgoing is net.",
            "A subset's own domestic boundary removes each directed internal-to-subset mover cell once "
            "from both gross totals, leaving its net unchanged relative to the sum of member domestic nets. "
            "An equivalent gross construction is the fixed-exterior-only margin plus flows between "
            "subset members and excluded counties in the fixed panel.",
            "Fixed-exterior-only restricts member counties but excludes all partners in the original "
            "panel, even counties outside the subset. It is not generally the subset's own boundary. "
            "The two scopes coincide for the full panel.",
            "The donor uses published domestic mover margins and requires matched support for the six "
            "non-diagonal panel cells. Unallocated exterior remains an aggregate residual; it does not "
            "reconstruct suppressed or unpublished dyads or assign destinations.",
            "These are adjusted gross income and matched-filing-unit directions, not government revenue, "
            "resident welfare, return propensity, causal mobility effects, or predictions. "
            "Strict opposition requires opposite nonzero signs; zero is not strict reversal.",
        ],
        "waves": {name: build_wave(data["waves"][name], PANEL) for name in WAVES},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new path (never overwritten)")
    args = parser.parse_args()
    rendered = json.dumps(replay(), indent=2, sort_keys=True) + "\n"
    if args.output is None:
        print(rendered, end="")
    else:
        with args.output.open("x", encoding="utf-8") as file:
            file.write(rendered)


if __name__ == "__main__":
    main()
