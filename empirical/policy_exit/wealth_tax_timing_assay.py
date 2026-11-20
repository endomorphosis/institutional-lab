"""Exact synthetic origin-receipt assay with matched annual endpoints."""
from fractions import Fraction as F
from hashlib import sha256
import json

from .wealth_tax_admission_assay import INITIAL, ORIGIN, ROOT, replay, run_phase
from .wealth_tax_target import exact

GAIN = F(3)
PER_PERIOD_RECEIPT = F(4)
DISCOUNT = F(1, 2)
MOVER = 'sensitive1'


def scenario(departure_phase):
    if type(departure_phase) is not int or departure_phase not in (1, 2):
        raise ValueError('departure phase must be 1 or 2')
    locations = dict(INITIAL)
    ledger = []
    receipts = []
    for phase in (1, 2):
        requests = {MOVER: ['C']} if phase == departure_phase else {}
        locations, record = run_phase(locations, requests, dict(O=0, B=0, C=1), phase)
        ledger.append(record)
        if replay(INITIAL, ledger) != locations:
            raise AssertionError('allocation differs from chronological replay')
        weight = DISCOUNT ** (phase - 1)
        received = PER_PERIOD_RECEIPT if locations[MOVER] == ORIGIN else F(0)
        receipts.append(dict(phase=phase, assigned_site=locations[MOVER], weight=exact(weight),
                             no_extraction_receipt=exact(PER_PERIOD_RECEIPT),
                             extraction_receipt=exact(received),
                             discounted_loss=exact(weight * (PER_PERIOD_RECEIPT - received))))
    outflow = sorted(resident for resident, site in INITIAL.items()
                     if site == ORIGIN and locations[resident] != ORIGIN)
    loss = sum((PER_PERIOD_RECEIPT * DISCOUNT ** (r['phase'] - 1)
                for r in receipts if r['assigned_site'] != ORIGIN), F(0))
    return dict(departure_phase=departure_phase, gross_annual_outflow=outflow,
                final_sites=locations, ledger=ledger, receipts=receipts,
                origin_discounted_receipt_loss=exact(loss),
                extraction_minus_restraint=exact(GAIN - loss), weak_restraint=GAIN <= loss)


def evaluate(root=ROOT):
    prior = root / 'validation/wealth_tax_routing_assay/report.json'
    digest = sha256(prior.read_bytes()).hexdigest()
    expected = 'bbce071a5703bf03972906a03ef4a3485f8b65338c55f27d49dc1fd7fe32aada'
    if digest != expected:
        raise ValueError('pinned routing receipt changed')
    early, late = scenario(1), scenario(2)
    if (early['gross_annual_outflow'], early['final_sites']) != (
            late['gross_annual_outflow'], late['final_sites']):
        raise AssertionError('timing scenarios do not match annual endpoints')
    return dict(predecessor_sha256=digest, no_extraction_sites=INITIAL,
                first_period_gain=exact(GAIN), discount=exact(DISCOUNT),
                scenarios=dict(early=early, late=late),
                scope='synthetic branch and receipt assumptions; no empirical or behavioral validation')


if __name__ == '__main__':
    print(json.dumps(evaluate(), indent=2, sort_keys=True))
