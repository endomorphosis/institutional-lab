"""Typed comparison against one source-pinned Swedish annual outflow estimand."""
from dataclasses import asdict, dataclass
from fractions import Fraction as F
from hashlib import sha256
import json
from pathlib import Path

URL = 'https://www.nber.org/system/files/working_papers/w32153/w32153.pdf'
DIGEST = '066e8ea4ab162cfd82dd0182e1965edf1c94767e98c8dfb08c149b477c2720ab'
BYTES = 1886045
POINT = F(-168,1000)
REPORTED_SE = F(53,1000)
BRIDGES = ('population', 'boundary_and_clock', 'policy_and_exposure',
           'risk_set_and_estimator', 'comparability_and_identification')


@dataclass(frozen=True)
class Signature:
    population: str
    treated: str
    control: str
    origin: str
    destination: str
    risk_set: str
    outcome: str
    outcome_unit: str
    horizon: str
    estimation_window: tuple[int, int]
    reform: str
    policy_variable: str
    coefficient_unit: str
    estimator: str


TARGET = Signature(
    population='Swedish linked administrative wealth and migration study population',
    treated='individuals in predicted top 2 percent of household net wealth',
    control='individuals in predicted percentiles 80 to 90 of household net wealth',
    origin='Sweden at start of calendar year',
    destination='outside Sweden at end of same calendar year',
    risk_set='group-year individuals at risk of leaving Sweden, not just movers',
    outcome='annual registered gross out-migration flow rate',
    outcome_unit='probability fraction',
    horizon='one calendar year per group-year outcome',
    estimation_window=(2001,2013),
    reform='Swedish wealth tax repeal, January 2007',
    policy_variable='log(1 minus group effective average wealth-tax rate)',
    coefficient_unit='annual outflow probability fraction per log net-of-tax-rate unit',
    estimator='Eq.4 group-year 2SLS, treated x post instrument, group and post indicators',
)


def exact(x):
    x = F(x)
    return dict(numerator=x.numerator, denominator=x.denominator)


def verify_source(path):
    h = sha256()
    size = 0
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1048576), b''):
            h.update(block)
            size += len(block)
    if size != BYTES or h.hexdigest() != DIGEST:
        raise ValueError('source PDF differs from the reviewed January 2026 revision')
    return dict(url=URL, sha256=DIGEST, bytes=BYTES, version='revised January 2026',
                doi='10.3386/w32153', anchor='Sections 3.1 and 5.1–5.2; Equation 4; Figure 3B (printed p.44, PDF p.45); Figure 4A')


def assess(signature, *, purpose, candidate_kind, mappings=None, coefficient=None):
    """Allow a numerical difference only under declared matching dimensions."""
    if not isinstance(signature, Signature) or candidate_kind not in ('study_comparison', 'simulation'):
        raise ValueError('typed signature and explicit study or simulation kind required')
    simulated = candidate_kind == 'simulation'
    mismatches = [k for k in asdict(TARGET) if getattr(signature,k) != getattr(TARGET,k)]
    bridges = mappings if isinstance(mappings,dict) else {}
    missing = [k for k in BRIDGES if type(bridges.get(k)) is not str or not bridges[k].strip()] if simulated else []
    extra = sorted(set(bridges)-set(BRIDGES),key=repr) if simulated else []
    supported = purpose == 'compare_annual_outflow_coefficient'
    if coefficient is not None and type(coefficient) not in (int,F):
        raise ValueError('coefficient must be an exact rational, not a rate or count object')
    allowed = supported and not mismatches and not missing and not extra
    return dict(status='conditional_comparison_only' if allowed else 'refuse', candidate_kind=candidate_kind,
                dimension_mismatches=mismatches, missing_simulation_bridges=missing,
                unknown_simulation_bridges=[repr(x) for x in extra],
                unsupported_purpose=not supported,
                candidate_minus_printed_point=exact(coefficient-POINT) if allowed and coefficient is not None else None,
                permission_is_not_external_validation=True,
                universal_exit_probability=None, institutional_feasibility=None,
                owner_loss=None, owner_discipline=None)


def synthetic_scale_example():
    """Toy two-period Wald arithmetic, explicitly not a replication of Eq.4."""
    change_in_log_net_of_tax = F(5,1000)
    control = F(1,1000)
    decrement = POINT * change_in_log_net_of_tax
    alternatives = []
    for before in (F(2,1000),F(12,1000)):
        after=before+decrement
        contrast=((after-before) - (control-control))/change_in_log_net_of_tax
        alternatives.append(dict(treated_before=exact(before),treated_after=exact(after),
                                 unchanged_control=exact(control),toy_wald_coefficient=exact(contrast)))
    return dict(scope='synthetic arithmetic only; not an estimate or simulator calibration',
                hypothetical_log_net_of_tax_change=exact(change_in_log_net_of_tax),
                alternatives=alternatives)


def evaluate(pdf):
    source=verify_source(pdf)
    return dict(source=source, study='Jakobsen, Kleven, Kolsrud, Landais, and Muñoz, Taxing Top Wealth',
                target_signature=asdict(TARGET), estimate=exact(POINT), reported_standard_error=exact(REPORTED_SE),
                confidence_interval=dict(level=exact(F(95,100)), location='Figure 4A, Sweden predicted wealth',
                                         exact_endpoints=None, note='plotted; no numeric endpoints transcribed'),
                additional_scope=dict(
                    risk_set_note='person group-year rate as specified by study; exact microdata cell counts not reconstructed',
                    effective_rate='wealth tax payments divided by total household net wealth',
                    treatment_context='statutory above-threshold marginal rate 1.5% to zero; effective mean treated rate fell about 0.5 percentage points',
                    identifying_requirements=[
                        'credible untreated trends in annual migration for classified groups',
                        'repeal exposure supplies a relevant effective-tax first stage',
                        'no group-specific concurrent shocks or anticipation that confound the instrument',
                        'no direct differential instrument channel beyond effective tax for the slope interpretation',
                        'stable enough classification/measurement and no control contamination that invalidates comparison',
                    ]),
                illustrative_scaling=synthetic_scale_example(),
                refused_uses={p:assess(TARGET,purpose=p,candidate_kind='study_comparison') for p in
                              ('universal_exit_probability','resident_stock_elasticity','owner_loss','owner_discipline')},
                unmatched_simulation=assess(TARGET,purpose='compare_annual_outflow_coefficient',candidate_kind='simulation'),
                scope='conditional before/after policy-response target; no re-estimation, universal feasibility or payoff inference')


if __name__ == '__main__':
    import sys
    print(json.dumps(evaluate(sys.argv[1]),indent=2,sort_keys=True))
