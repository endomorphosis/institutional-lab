"""Independently check the published-summary compatibility witnesses."""
import argparse
from collections import Counter
from fractions import Fraction as Q
import hashlib
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def require(ok):
    if not ok:
        raise ValueError("independent compatibility check failed")


def stats(histogram):
    n = sum(histogram.values())
    median_ranks = (n // 2, n // 2 + 1)
    require(n > 0 and n % 2 == 0 and all(d >= 0 and w > 0 for d, w in histogram.items()))
    central = []
    end = 0
    for d, w in sorted(histogram.items()):
        central.extend(d for rank in median_ranks if end < rank <= end + w)
        end += w
    return n, central, Q(sum(central), 2), Q(sum(d * w for d, w in histogram.items()), n)


def evaluate(pdf):
    if pdf is not None:
        pin = json.loads((HERE / "sources.json").read_bytes())["study"]
        raw = pdf.read_bytes()
        require((len(raw), hashlib.sha256(raw).hexdigest()) == (pin["bytes"], pin["sha256"]))
    t = json.loads((HERE / "table4.json").read_bytes())
    d = t["deadline_days"]
    a, m = [Counter(dict(t["synthetic_histograms"][key]))
            for key in ("acquisition", "master_lease")]
    summaries = t["groups"]
    slack = Q(1, 20)
    for (name, hist) in zip(("acquisition", "master_lease", "pooled"), (a, m, a + m)):
        n, rank, median, mean = stats(hist)
        displayed = summaries[name]
        require(n == displayed["complete"])
        # Exact rationals compare to inclusive one-decimal reporting intervals.
        require(all(abs(value - Q(displayed[key])) <= slack
                    for value, key in ((median, "median"), (mean, "mean"))))
        print(f"{name}: n={n}; central={rank}; median={median}; mean={mean}")
    a_n, m_n, p_n = (summaries[key]["complete"] for key in ("acquisition", "master_lease", "pooled"))
    a_hi = Q(summaries["acquisition"]["median"]) + slack
    m_lo = Q(summaries["master_lease"]["median"]) - slack
    p_lo = Q(summaries["pooled"]["median"]) - slack
    require(a_n + m_n == p_n and all(n % 2 == 0 for n in (a_n, m_n, p_n)))
    # Acquisition median forces at least a_n/2 fast; the other two
    # lower median bounds prohibit more than their half from being fast.
    require(a_hi < d < min(m_lo, p_lo))
    a_min, m_max = a_n // 2, m_n // 2
    require(a_min + m_max == p_n // 2)
    # If m=m_max, a=a_min necessarily. Then pooled rank p_n/2 is fast;
    # rank p_n/2+1 is at most acquisition's upper central statistic,
    # whose value is at most twice its median by nonnegativity.
    require(d < 2 * a_hi and d + 2 * a_hi < 2 * p_lo)
    m_max -= 1
    bound = Q(a_min, a_n) - Q(m_max, m_n)
    fast = lambda h: sum(w for days, w in h.items() if days <= d)
    a_fast, m_fast = fast(a), fast(m)
    require((a_fast, m_fast) == (a_min, m_max))
    print(f"sharp complete-case contrast: {bound}; counts={a_fast},{m_fast}")
    print(f"excluded half/half: pooled central sum <= {d + 2*a_hi}, required >= {2*p_lo}")

    total = t["placement_extract"] - p_n
    require(total == 160 and 15 <= d < 90)
    signs_by_allocation = []
    evaluated = 0
    global_lo, global_hi = None, None
    for extra_a in range(total + 1):
        extra_m = total - extra_a
        den_a, den_m = a_n + extra_a, m_n + extra_m
        lo_num = hi_num = None
        signs = set()
        for h, k in product(range(extra_a + 1), range(extra_m + 1)):
            cross = (a_fast + h) * den_m - (m_fast + k) * den_a
            lo_num = cross if lo_num is None else min(lo_num, cross)
            hi_num = cross if hi_num is None else max(hi_num, cross)
            signs.add((cross > 0) - (cross < 0))
            evaluated += 1
        lo, hi = Q(lo_num, den_a * den_m), Q(hi_num, den_a * den_m)
        require(lo == Q(a_fast, den_a) - Q(m_fast + extra_m, den_m))
        require(hi == Q(a_fast + extra_a, den_a) - Q(m_fast, den_m))
        signs_by_allocation.append(signs)
        global_lo = lo if global_lo is None else min(global_lo, lo)
        global_hi = hi if global_hi is None else max(global_hi, hi)
        if extra_a == 80:
            print(f"80/80 fixed-histogram endpoints: {lo}, {hi}")
    reversals = sum(-1 in signs and 1 in signs for signs in signs_by_allocation)
    print(f"fixed-histogram allocations={len(signs_by_allocation)}; "
          f"completion counts checked={evaluated}; both strict signs={reversals}; "
          f"outer endpoints={global_lo},{global_hi}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="optionally verify the study PDF byte pin")
    evaluate(parser.parse_args().source)
