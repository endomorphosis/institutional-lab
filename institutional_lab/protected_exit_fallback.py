"""Finite three-resident diagnostic for protecting a standby fallback."""

import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import product
import json

ARMS = ("exclusive", "unprotected", "protected")
CHOICES = ("stay", "direct_c", "standby_b")
TAPES = tuple(product((False, True), repeat=2))
# (False, True) is only Y; (True, False) is only X.
ROUTES = ("xb", "yb", "yc", "zc")
LEDGERS = tuple(product((41, 45), (6, -6), (5, -5)))
CUTOFF = 1


def final_routes(x_ready, y_ready, arm, choice, lag):
    """Return one world; reoffering C never creates another seat."""
    if arm not in ARMS or choice not in CHOICES:
        raise ValueError("unknown arm or choice")
    if choice == "standby_b" and arm == "exclusive":
        raise ValueError("no standby in the exclusive arm")
    if type(lag) is not int or lag < 0:
        raise ValueError("lag must be a nonnegative integer")
    if type(x_ready) is not bool or type(y_ready) is not bool:
        raise ValueError("readiness must be boolean")
    xb = x_ready
    if not y_ready or choice == "stay":
        yb, yc, zc = False, False, True
    elif choice == "direct_c":
        yb, yc, zc = False, True, False
    elif arm == "unprotected":
        yb, yc, zc = not xb, False, True
    else:
        yb = not xb
        yc = not yb
        zc = yb and 1 + lag <= CUTOFF
    return tuple(map(int, (xb, yb, yc, zc)))


def profiles(tickets, arm, lag):
    """Scores are scaled by the total mass 4, not conditional estimates."""
    if (len(tickets) != 4 or any(type(n) is not int or n < 0 for n in tickets)
            or sum(tickets) != 4):
        raise ValueError("four nonnegative integer counts must sum to four")
    rows = {}
    choices = CHOICES[:2] if arm == "exclusive" else CHOICES
    for choice in choices:
        branch = [final_routes(x, y, arm, choice, lag) for x, y in TAPES]
        xb, yb, yc, zc = counts = [
            sum(n * f[r] for n, f in zip(tickets, branch))
            for r in range(len(ROUTES))
        ]
        rows[choice] = {
            "branch": branch, "routes4": counts, "exits4": sum(counts),
            "y_score4": 10 * yb + 4 * yc, "b_use4": xb + yb,
        }
    max_score = max(row["y_score4"] for row in rows.values())
    return rows, tuple(c for c, row in rows.items() if row["y_score4"] == max_score)


def margin4(row, ledger):
    gain4, yb_loss, zc_loss = ledger
    xb, yb, yc, zc = row["routes4"]
    return gain4 - 4 * xb - yb_loss * yb - 6 * yc - zc_loss * zc


def ticket_grid():
    """Enumerate weak compositions of four into four labelled states."""
    return ((n, y, x, 4 - n - y - x)
            for n in range(5) for y in range(5 - n) for x in range(5 - n - y))


def paired_grid():
    out = []
    for tickets, lag in product(ticket_grid(), (0, 1)):
        profiles_by_arm = {arm: profiles(tickets, arm, lag) for arm in ARMS}
        pairs = {}
        for arm in ARMS[:2]:
            base_rows, base_choices = profiles_by_arm[arm]
            protected_rows, protected_choices = profiles_by_arm["protected"]
            pairs[arm] = [
                {"choices": (old, new), "margins4": [
                    (margin4(base_rows[old], ledger), margin4(protected_rows[new], ledger))
                    for ledger in LEDGERS
                ]}
                for old, new in product(base_choices, protected_choices)
            ]
        out.append({"tickets": tickets, "lag": lag, "arms": profiles_by_arm, "pairs": pairs})
    return out


def _summary(rows):
    out = {}
    for lag, arm in product((0, 1), ARMS[:2]):
        counts = dict.fromkeys((
            "pairs", "more_y_fewer_z", "fewer_exits", "same_exits", "more_exits",
            "strict_deterrence_added", "strict_deterrence_lost",
        ), 0)
        for row in rows:
            if row["lag"] != lag:
                continue
            for pair in row["pairs"][arm]:
                old, new = pair["choices"]
                before = row["arms"][arm][0][old]
                after = row["arms"]["protected"][0][new]
                a, b = before["routes4"], after["routes4"]
                d = after["exits4"] - before["exits4"]
                counts["pairs"] += 1
                counts["more_y_fewer_z"] += b[1] + b[2] > a[1] + a[2] and b[3] < a[3]
                counts["fewer_exits" if d < 0 else "more_exits" if d > 0 else "same_exits"] += 1
                counts["strict_deterrence_added"] += sum(u > 0 > v for u, v in pair["margins4"])
                counts["strict_deterrence_lost"] += sum(u < 0 < v for u, v in pair["margins4"])
        out[f"{arm}_lag{lag}"] = counts
    return out


def report(rows):
    def public_fixture(r):
        return {
            "lag": r["lag"],
            "best": {arm: [
                {"choice": c,
                 **{k.removesuffix("4"): str(Fraction(v, 4))
                    for k, v in stats[c].items() if k not in ("branch", "routes4")},
                 "routes": {key: str(Fraction(n, 4))
                            for key, n in zip(ROUTES, stats[c]["routes4"])},
                 "margin_primary": str(Fraction(margin4(stats[c], (41, 6, 5)), 4)),
                 "margin_negative_z": str(Fraction(margin4(stats[c], (41, 6, -5)), 4))}
                for c in chosen
            ] for arm, (stats, chosen) in r["arms"].items()},
        }

    return {
        "scope": "synthetic, no fitted parameters or society result",
        "tapes": TAPES, "routes": ROUTES, "scaled_gain_yb_loss_zc_loss": LEDGERS,
        "physical_rows": len(rows),
        "full_grid_sha256": sha256((canonical(rows) + "\n").encode()).hexdigest(),
        "summary": _summary(rows),
        "worked_fixture": [public_fixture(r) for r in rows if r["tickets"] == (0, 2, 0, 2)],
    }


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="emit every branch and paired comparison")
    args = parser.parse_args()
    rows = paired_grid()
    print(canonical(rows) if args.full else json.dumps(report(rows), sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
