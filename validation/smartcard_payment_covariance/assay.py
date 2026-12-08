"""Exact rounding sensitivity for paired official and survey payment estimates."""

from fractions import Fraction as F
import json
from pathlib import Path
import re
import sys


HERE=Path(__file__).resolve().parent
ODD=(0,2,4)
EVEN=(1,3,5)


def rounded(x):
    if not isinstance(x,str) or not re.fullmatch(r"-?\d+(?:\.\d+)?",x):
        raise ValueError("use the printed signed decimal cell")
    v=F(x)
    precision=len(x.partition(".")[2])
    half=F(1,2*10**precision)
    return v-half,v+half


def rho(a,b,d):
    return (a*a+b*b-d*d)/(2*a*b)


def render_range(lo,hi):
    return [str(lo),str(hi)]


def compatible_difference(displayed):
    if len(displayed)!=3:
        raise ValueError("need official, receipt and paired-gap values")
    (lo_a,hi_a),(lo_b,hi_b),(lo_d,hi_d)=map(rounded,displayed)
    diff=(lo_a-hi_b,hi_a-lo_b)
    common=(max(diff[0],lo_d),min(diff[1],hi_d))
    if common[0]>common[1]:
        raise ValueError("displayed estimates cannot obey the shared linear contrast")
    return diff,common


def infer(effect,se):
    if len(se)!=3:
        raise ValueError("need a common-design official, receipt and paired-gap triple")
    diff,common=compatible_difference(effect)
    (la,ua),(lb,ub),(ld,ud)=map(rounded,se)
    if min(la,lb,ld)<=0:
        raise ValueError("standard errors must be positive over their rounding intervals")
    # rho(a',b,d) - rho(a,b,d) = (a'-a)*(a'a-b²+d²)/(2*a'a*b).
    # If each lower bound is nonnegative, the corners are sharp.
    if min(la*la-ub*ub+ld*ld,lb*lb-ua*ua+ld*ld)<0:
        raise ValueError("monotonicity not certified on this SE box")
    lo_raw,hi_raw=rho(la,lb,ud),rho(ua,ub,ld)
    lo,hi=max(F(-1),lo_raw),min(F(1),hi_raw)
    if lo>hi:
        raise ValueError("rounded variances incompatible with paired PSD")
    cov_lo=(la*la+lb*lb-ud*ud)/2
    cov_hi=(ua*ua+ub*ub-ld*ld)/2
    # In the recorded cases the entire SE box is compatible with PSD;
    # reject rather than label arbitrary clipped covariance extrema sharp.
    if (lo,hi)!=(lo_raw,hi_raw):
        raise ValueError("covariance extrema need extra PSD analysis")
    a,b,d=map(F,se)
    return dict(
        rounded_effect_difference_range=render_range(*diff),
        rounded_common_gap_effect_range=render_range(*common),
        central_covariance=str((a*a+b*b-d*d)/2),
        covariance_rounding_range=render_range(cov_lo,cov_hi),
        central_correlation=str(rho(a,b,d)),correlation_rounding_range=render_range(lo,hi),
        independent_gap_variance=str(a*a+b*b),paired_reported_gap_variance=str(d*d),
        difference_of_variances_lower=str(la*la+lb*lb-ud*ud),
    )


def build(source):
    if source["schema"]!=1 or set(source["panels"])!={"NREGS","SSP"}:
        raise ValueError("expected both registered Table 3 panels")
    out={}
    for name,p in source["panels"].items():
        if any(len(p[k])!=6 for k in ("effect","se","control_mean","cases")):
            raise ValueError("expected all six published columns")
        if any(type(n) is not int or n<=0 for n in p["cases"]):
            raise ValueError("invalid case count")
        odd=[p["cases"][i] for i in ODD]
        if len(set(odd))!=1:
            raise ValueError("unadjusted columns report different sample counts")
        effects,errors,means=[[p[k][i] for i in ODD] for k in ("effect","se","control_mean")]
        _,compatible_means=compatible_difference(means)
        out[name]=dict(
            printed=p,
            unadjusted=dict(columns=[1,3,5],equal_reported_count=odd[0],
                            rounded_common_control_gap_range=render_range(*compatible_means),
                            **infer(effects,errors)),
            adjusted=dict(columns=[i+1 for i in EVEN],
                          status="not_a_certified_common_design",
                          reason="baseline GP mean of respective dependent variable"),
        )
    return dict(schema=1,panels=out,note="Conditional common-estimator bridge using rounded margins; not raw linkage, new inference or a measured mechanism.")


def render():
    return (json.dumps(build(json.loads((HERE/"source.json").read_bytes())),sort_keys=True,indent=2)+"\n").encode()


if __name__=="__main__":
    if len(sys.argv)!=1:
        raise SystemExit("usage: python -m validation.smartcard_payment_covariance.assay")
    sys.stdout.buffer.write(render())
