"""Reference-order sensitivity of an exact descriptive decomposition."""
from fractions import Fraction as F
import json
from . import decomposition as d
from . import transfer, pilot


def audit(symmetric):
    """Allocate the interaction to either term, using exact endpoint values."""
    totals = {key: F(0) for key in ('composition_first', 'rate_after_composition',
                                   'rate_first', 'composition_after_rate', 'interaction')}
    cells = {}
    for age in d.AGES:
        cell = symmetric['by_age'][age]
        w0, w1, r0, r1 = (F(cell[key]['exact']) for key in
                          ('prior_weight', 'target_weight', 'prior_rate', 'target_rate'))
        values = {'composition_first': (w1-w0)*r0,
                  'rate_after_composition': w1*(r1-r0),
                  'rate_first': w0*(r1-r0),
                  'composition_after_rate': (w1-w0)*r1,
                  'interaction': (w1-w0)*(r1-r0)}
        delta = w1*r1-w0*r0
        if (values['composition_first'] + values['rate_after_composition'] != delta
                or values['rate_first'] + values['composition_after_rate'] != delta
                or values['composition_after_rate'] - values['composition_first'] != values['interaction']
                or (values['composition_first'] + values['composition_after_rate'])/2
                != F(cell['composition']['exact'])
                or (values['rate_first'] + values['rate_after_composition'])/2
                != F(cell['within_age_rate']['exact'])):
            raise ArithmeticError('Reference-order identity failed')
        cells[age] = {key: d.number(value) for key, value in values.items()}
        for key, value in values.items():
            totals[key] += value
    change = F(symmetric['summary']['pooled_change']['exact'])
    if (totals['composition_first'] + totals['rate_after_composition'] != change
            or totals['rate_first'] + totals['composition_after_rate'] != change):
        raise ArithmeticError('Pooled reference-order identity failed')
    totals['pooled_change'] = change
    totals['symmetric_composition'] = (totals['composition_first']+totals['composition_after_rate'])/2
    totals['symmetric_within_age_rate'] = (totals['rate_first']+totals['rate_after_composition'])/2
    return {'age_order': list(d.AGES), 'by_age': cells,
            'summary': {key: d.number(value) for key, value in totals.items()}}


def evaluate(prior_root=transfer.PRIOR, target_root=pilot.ROOT):
    # One validated read-once evaluation; do not reopen sources for the audit.
    source = d.evaluate(prior_root, target_root)
    provenance = {key: value for key, value in source.items()
                  if key not in ('schema', 'evaluation', 'scope')}
    return {'schema': 'institutional-lab/pums-dc-decomposition-order/v1', **provenance,
            'evaluation': audit(source['evaluation']),
            'scope': 'Exact reference-order sensitivity of the descriptive 2023-to-2024 DC '
                     'PUMS age-composition/rate decomposition. Composition-first changes weights '
                     'at prior rates then rates at target weights; rate-first reverses that '
                     'arithmetic path. Neither order is an observed temporal sequence or causal '
                     'intervention. Their midpoint is the retained symmetric decomposition. '
                     'Full estimates only; no uncertainty interval, significance test, paired '
                     'cross-year replicates, individual transitions, institutional finding, '
                     'simulator calibration/default change or new Lean proof.'}


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2))
