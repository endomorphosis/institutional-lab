"""Exact marginal sensitivity of paired project-type menus."""

from collections import Counter
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
LABELS = ("women_narrower", "same_size", "women_wider")


def check_inputs(n, cap, general, women):
    if (any(type(x) is not int for x in (n, cap, general, women))
            or n < 1 or cap < 1 or not 0 <= general <= n*cap or not 0 <= women <= n*cap):
        raise ValueError("impossible integer margin domain")


def fill(amount, floors, ceilings):
    residual = amount-sum(floors)
    out = list(floors)
    for i, floor in enumerate(floors):
        extra = min(residual, ceilings[i]-floor)
        out[i] += extra
        residual -= extra
    if residual != 0:
        raise ValueError("allocation exceeds independent capacities")
    return out


def reconstruct(n, cap, general, positive_count, negative_count, positive_gap, negative_gap):
    gaps = fill(positive_gap, [1]*positive_count, [cap]*positive_count)
    gaps += [-d for d in fill(negative_gap, [1]*negative_count, [cap]*negative_count)]
    gaps += [0]*(n-positive_count-negative_count)
    common = fill(general-negative_gap, [0]*n, [cap-abs(d) for d in gaps])
    pairs = [(value+max(0,-d), value+max(0,d)) for value, d in zip(common,gaps,strict=True)]
    return [[g,w,count] for (g,w),count in sorted(Counter(pairs).items())]


def verify_witness(table, n, cap, general, women, triple):
    if any(not (0 <= g <= cap and 0 <= w <= cap and count > 0) for g,w,count in table):
        raise ValueError("out-of-domain witness")
    observed = (sum(t for _,_,t in table),sum(g*t for g,_,t in table),sum(w*t for _,w,t in table))
    signs = tuple(sum(count for g,w,count in table if (w>g,w==g,w<g)[i]) for i in range(3))
    if observed != (n,general,women) or signs != triple:
        raise ValueError("witness does not attain the requested margins and signs")


def supports(n, cap, general, women):
    """Report each possible sign triple, with an exact implication witness.

    For a positive group, its gap is between one and cap; negative
    groups have the same bounds on magnitude. Given these gaps there
    is room for common exclusions of cap minus the local magnitude.
    Independent integer ranges reach every integer between sum bounds.
    """
    check_inputs(n,cap,general,women)
    out = {}
    delta = women-general
    for positive_count in range(n+1):
        for negative_count in range(n-positive_count+1):
            # Use positive_gap - negative_gap = women - general.
            low = max(positive_count,negative_count+delta)
            high = min(cap*positive_count,cap*negative_count+delta)
            for positive_gap in range(low,high+1):
                negative_gap = positive_gap-delta
                common = general-negative_gap
                if 0 <= common <= cap*n-positive_gap-negative_gap:
                    s = (positive_count,n-positive_count-negative_count,negative_count)
                    out[s] = reconstruct(n,cap,general,positive_count,negative_count,
                                         positive_gap,negative_gap)
                    verify_witness(out[s],n,cap,general,women,s)
                    break
    return out


def case(n, cap, general, women):
    table = supports(n,cap,general,women)
    keys = sorted(table)
    def endpoint(which, metric):
        key = which(keys,key=metric)
        return dict(value=metric(key),triple=list(key),witness=table[key])
    return dict(max_exclusions=cap, min_available=4-cap,
                feasible_sign_triples=[list(t) for t in keys],
                bounds={name:dict(minimum=endpoint(min,metric),maximum=endpoint(max,metric))
                        for name,metric in zip((*LABELS,"narrower_minus_wider"),
                        (lambda s:s[0], lambda s:s[1], lambda s:s[2], lambda s:s[0]-s[2]),
                        strict=True)})


def build(source):
    if source["schema"] != 1 or source["table"] != 4 or source["type_categories"] != 4:
        raise ValueError("expected Olken Table 4's four types")
    x = source["observation_counts"]
    if len(x)!=6 or any(type(t) is not int or t <= 0 for t in x):
        raise ValueError("expected six printed row counts")
    all_full,g_full,w_full,all_restricted,g_restricted,w_restricted = x
    # Conditional group counts from the unrestricted four-row sets.
    # No joined group IDs are claimed for either specification.
    if (g_full+w_full!=all_full or g_restricted+w_restricted!=all_restricted
            or g_full%4 or w_full%4 or g_full!=w_full
            or not (g_restricted<=g_full and w_restricted<=w_full)):
        raise ValueError("inconsistent row totals or unsupported pairing frame")
    n=g_full//4
    general,women = g_full-g_restricted,w_full-w_restricted
    return dict(schema=1, empirical_row_counts=x, empirical_printed_joint_p=source["printed_joint_p"],
                conditional_matched_groups=n, excluded_type_rows=[general,women],
                sign_triple_order=list(LABELS),
                results=[case(n,cap,general,women) for cap in (3,2)],
                note="Feasible bounds conditional on a common matched group frame, not observed pairings or a treatment effect.")


def render():
    return (json.dumps(build(json.loads((HERE/"source.json").read_bytes())),sort_keys=True,indent=2)+"\n").encode()


if __name__ == "__main__":
    if len(sys.argv)!=1:
        raise SystemExit("usage: python -m validation.plebiscite_agenda.assay")
    sys.stdout.buffer.write(render())
