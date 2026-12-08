"""Sharp bounds for the pinned four-question Gervais ballot envelope."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "oregon_recall_stages" / "sources.json"
SOURCE_SHA = "db26846ced9e05c766628d9771931540318c9101596af1d04c2e23b620a1aafd"
REPORT = Path(__file__).with_name("report.json")


def outer_bounds(n, yes, k):
    """First-moment screen, strengthened at the union/intersection extremes."""
    total = sum(yes)
    denom = 5 - k
    lo = max(0, (total - (k - 1) * n + denom - 1) // denom)
    hi = min(n, total // k)
    if k == 1:
        lo = max(lo, max(yes))
    if k == 4:
        hi = min(hi, min(yes))
    return lo, hi


def balanced_degrees(size, count):
    if size == 0:
        if count:
            raise ValueError("nonzero degree in empty block")
        return []
    avg, remainder = divmod(count, size)
    return [avg + 1] * remainder + [avg] * (size - remainder)


def assign_yes(degrees, yes):
    remaining = list(yes)
    ballots = []
    for degree in degrees:
        selected = sorted(range(4), key=lambda i: (-remaining[i], i))[:degree]
        if any(remaining[i] <= 0 for i in selected):
            return None
        row = ["N"] * 4
        for i in selected:
            row[i] = "Y"
            remaining[i] -= 1
        ballots.append(row)
    if any(remaining):
        return None
    return ballots


def witness(n, yes, undervotes, k, count):
    """Produce one aggregate certificate, not an observed ballot table."""
    total = sum(yes)
    low_count = n - count
    for high_yes in range(max(k * count, total - (k - 1) * low_count),
                          min(4 * count, total) + 1):
        degrees = balanced_degrees(count, high_yes) + balanced_degrees(
            low_count, total - high_yes)
        ballots = assign_yes(degrees, yes)
        if ballots is None:
            continue
        for col, blanks in enumerate(undervotes):
            for row in ballots:
                if not blanks:
                    break
                if row[col] == "N":
                    row[col] = "U"
                    blanks -= 1
            if blanks:
                raise ValueError("cannot restore undervote margin")
        return dict(sorted(Counter("".join(row) for row in ballots).items()))
    raise ValueError("outer endpoint lacks a constructive certificate")


def summarize(n, yes, no, undervotes):
    if type(n) is not int or n <= 0 or any(len(v) != 4 for v in (yes, no, undervotes)):
        raise ValueError("expected four contests and positive ballot envelope")
    for row in zip(yes, no, undervotes, strict=True):
        if any(type(x) is not int or x < 0 for x in row) or sum(row) != n:
            raise ValueError("bad Yes/No/undervote margins")
    majority = n // 2 + 1
    bounds = []
    for k in range(1, 5):
        lo, hi = outer_bounds(n, yes, k)
        bounds.append(dict(k=k, lower=lo, upper=hi, lower_witness=witness(n, yes, undervotes, k, lo),
                           upper_witness=witness(n, yes, undervotes, k, hi),
                           majority="guaranteed" if lo >= majority else (
                               "possible" if hi >= majority else "not_reachable")))
    return dict(returned_ballots=n, yes=yes, no=no, undervotes=undervotes,
                strict_majority=majority, bounds=bounds)


def replay(source=SOURCE):
    raw = Path(source).read_bytes()
    if sha256(raw).hexdigest() != SOURCE_SHA:
        raise ValueError("Oregon recall-stages source SHA256 mismatch")
    entry = json.loads(raw)["sources"]["city_recall_canvass"]["facts"]
    return summarize(entry["returned_ballots"], *(
        [row[key] for row in entry["contests"]] for key in ("yes", "no", "undervotes")))


if __name__ == "__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(replay(), indent=2))
