"""Exact synthetic reweighting envelopes, not a reconstruction of survey rows."""
from fractions import Fraction as F
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
SCOPE=dict(schema=1,program="NREGS",outcome="reported_received_for_weeks_work_by_interview",
           unit="individual-week",weight="official_payment_amount",columns=[3,4,5,6])
PRINTED=("control_mean","cases","all_weeks_effect","all_weeks_se",
         "first_four_effect","first_four_se","last_three_effect","last_three_se","first_vs_last_p")


def bounds(weighted, ratio):
    if not isinstance(weighted,F) or not 0<=weighted<=1:
        raise ValueError("exact probability required")
    if type(ratio) is not int or ratio<1:
        raise ValueError("integer ratio cap at least one required")
    return weighted/(weighted+ratio*(1-weighted)), ratio*weighted/(ratio*weighted+1-weighted)


def summarize(paid,unpaid):
    rows=(paid,unpaid)
    if any(type(n) is not int or n<0 or type(w) is not int or w<=0 for n,w in rows):
        raise ValueError("nonnegative count and positive integer weight required")
    p,wp=paid
    u,wu=unpaid
    if p+u==0:
        raise ValueError("empty positive-weight cohort")
    return dict(count_share=F(p,p+u),weighted_share=F(p*wp,p*wp+u*wu))


def witness(q,ratio,upper):
    p=bounds(q,ratio)[int(upper)]
    pair=((p.numerator,1 if upper else ratio),
          (p.denominator-p.numerator,ratio if upper else 1))
    rec=summarize(*pair)
    if (rec["count_share"],rec["weighted_share"])!=(p,q):
        raise ValueError("endpoint witness mismatch")
    return dict(paid=pair[0],unpaid=pair[1],**rec)


def build(source):
    if any(source.get(k)!=v for k,v in SCOPE.items()):
        raise ValueError("wrong population, weighting or observation clock")
    if source.get("control_mean")!=[".9"]*4 or source.get("cases")!=[11854,11174]*2:
        raise ValueError("wrong printed anchor")
    if any(len(source.get(k,[]))!=2 for k in PRINTED[2:]):
        raise ValueError("missing printed comparisons")
    q=F(source["control_mean"][0])
    half=F(1,20)
    rows=[]
    for r in (1,3,9):
        lo,hi=bounds(q,r)
        rows.append(dict(stipulated_max_to_min_weight=r,exact_center_interval=[lo,hi],
                         conditional_display_envelope=[bounds(q-half,r)[0],bounds(q+half,r)[1]],
                         lower_witness=witness(q,r,False),upper_witness=witness(q,r,True),
                         lower_rounding_witness=witness(q-half,r,False),
                         upper_rounding_witness=witness(q+half,r,True)))
    return dict(schema=1,source_scope=SCOPE,printed={k:source[k] for k in PRINTED},
                weighted_anchor=q,conditional_closed_display_envelope=[q-half,q+half],
                positive_weight_ratio_assays=rows,empirical_weight_ratio=None,
                empirical_count_rate=None,empirical_fixed_deadline_rate=None)


def render(out):
    def exact(x):
        if isinstance(x,F):
            return str(x)
        raise TypeError(type(x))
    return json.dumps(out,default=exact,indent=2,sort_keys=True)+"\n"


if __name__=="__main__":
    if len(sys.argv)!=1:
        raise SystemExit("usage: python -m validation.smartcard_paid_yet_weights.assay")
    print(render(build(json.loads((HERE/"source.json").read_bytes()))),end="")
