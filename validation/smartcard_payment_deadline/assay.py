"""Timing-moment counterexamples, not estimates of actual deadline receipt."""
from fractions import Fraction
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SCOPE = dict(
    schema=1, columns=[5,6,7,8], panel="NREGS", unit="individual-week", time_unit="days",
    lag_start="end_of_study_week", lag_end="payment_received",
    deviation_reference="week_specific_mandal_level_median_lag", deadline_inclusive_days=14,
)


def summarize(weeks, cutoff):
    if type(cutoff) is not int or cutoff < 0:
        raise ValueError("deadline must be a nonnegative integer day")
    n = sx = sd = timely = 0
    if not weeks:
        raise ValueError("at least one week is required")
    for center,bins in weeks:
        if type(center) is not int or center < 0 or not bins:
            raise ValueError("invalid reference median")
        if any(type(x) is not int or x < 0 or type(w) is not int or w <= 0 for x,w in bins):
            raise ValueError("days and positive integer weights required")
        g = sum(w for _,w in bins)
        if max(sum(w for x,w in bins if x < center),sum(w for x,w in bins if x > center))*2 >= g:
            raise ValueError("not a unique within-week median")
        n += g
        sx += sum(x*w for x,w in bins)
        sd += sum(abs(x-center)*w for x,w in bins)
        timely += sum(w for x,w in bins if x <= cutoff)
    return dict(count=n,lag_total=sx,absolute_deviation_total=sd,timely_count=timely,
                mean_lag=Fraction(sx,n),mean_absolute_deviation=Fraction(sd,n),
                timely_share=Fraction(timely,n))


def variable_center(n):
    if type(n) is not int or n < 2:
        raise ValueError("n must be an integer at least two")
    return [[14,[[14,8*(n-1)]]],
            [14+20*n,[[14+4*n,3],[14+20*n,2],[14+36*n,3]]]]


def build(source):
    if any(source.get(k)!=v for k,v in SCOPE.items()):
        raise ValueError("timing or deadline scope mismatch")
    if source.get("control_mean") != ["34","34","12","12"] or source.get("cases") != [14213,7201,14213,7201]:
        raise ValueError("unapproved timing anchor")
    if any(len(source.get(k,[]))!=4 for k in ("effect","se")):
        raise ValueError("missing printed comparisons")
    rows =[
        ("fixed_reference_lower",[[34,[[18,3],[34,2],[50,3]]]],Fraction(0)),
        ("fixed_reference_sharp_upper",[[34,[[14,3],[34,4],[54,3]]]],Fraction(3,10)),
    ]
    rows += [(f"variable_reference_n{n}",variable_center(n),Fraction(n-1,n)) for n in (2,4,20)]
    out = []
    for label,weeks,expected in rows:
        rec = summarize(weeks,source["deadline_inclusive_days"])
        if (rec["mean_lag"],rec["mean_absolute_deviation"],rec["timely_share"]) != (34,12,expected):
            raise ValueError(f"{label}: witness does not hit its declared moments")
        out.append(dict(id=label,weeks=weeks,summary=rec))
    return dict(
        schema=1, source_scope=SCOPE, printed=dict(**{k:source[k] for k in ("control_mean","effect","se","cases")}),
        fixed_reference_bounds=dict(reference_day=34,lower=0,upper=Fraction(3,10),lower_deviation_budget=6),
        variable_reference_ceiling=dict(supremum=1,attained=False,support_ceiling_assumed=False),
        witnesses=out, empirical_deadline_share=None,
        limitation="Synthetic timing observations at exact printed centers; no fitted treatment or control distribution.",
    )


def render(value):
    def exact(x):
        if isinstance(x,Fraction):
            return str(x)
        raise TypeError(type(x))
    return json.dumps(value,default=exact,indent=2,sort_keys=True)+"\n"


if __name__=="__main__":
    if len(sys.argv)!=1:
        raise SystemExit("usage: python -m validation.smartcard_payment_deadline.assay")
    print(render(build(json.loads((HERE/"source.json").read_bytes()))),end="")
