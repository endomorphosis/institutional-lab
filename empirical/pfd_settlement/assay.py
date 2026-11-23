"""Exact year-end status bounds; no matching of people or future cohorts."""
from hashlib import sha256
import json
from pathlib import Path

SOURCE = Path(__file__).with_name('source.json')
APPLICATION = {'eligible', 'denied_not_appealing', 'in_review', 'denied_in_appeal'}
PAYMENT = {'direct_deposit', 'warrant', 'multiple_methods', 'fully_reduced', 'not_paid'}


def overlap_bounds(total, left, right):
    """Sharp integer overlap interval for subsets of an anonymous universe."""
    if any(type(n) is not int for n in (total, left, right)) or not (
            0 <= left <= total and 0 <= right <= total):
        raise ValueError('Invalid marginal counts')
    return [max(0, left+right-total), min(left,right)]


def checked_partition(total, data, names):
    if set(data) != names or any(type(v) is not int or v < 0 for v in data.values()) or sum(data.values()) != total:
        raise ValueError('Status partition does not reconcile')
    return data


def evaluate(path=SOURCE):
    raw = path.read_bytes()
    src = json.loads(raw)
    if src['schema'] != 'institutional-lab/alaska-pfd-yearend-source/v1':
        raise ValueError('Unsupported source schema')
    results = []
    for row in src['snapshots']:
        n = row['applicants']
        if type(n) is not int or n <= 0 or row['as_of'] != f"{row['year']}-12-31" or row['report'] not in src['sources']:
            raise ValueError('Expected positive year-end cohort size and source')
        a = checked_partition(n,row['application_status'],APPLICATION)
        p = checked_partition(n,row['payment_status'],PAYMENT)
        eligible = a['eligible']
        paid_to_applicant = p['direct_deposit']+p['warrant']+p['multiple_methods']
        issued_including_offsets = paid_to_applicant+p['fully_reduced']
        without_applicant_payment = n-paid_to_applicant
        nesting = None
        if issued_including_offsets <= eligible:
            # This is a conditional interpretation, not a joined row in the source.
            nesting = dict(eligible_not_paid=eligible-issued_including_offsets,
                           eligible_without_applicant_payment=eligible-paid_to_applicant)
        results.append(dict(year=row['year'],as_of=row['as_of'],report=row['report'],
                            applicants=n,eligible=eligible,not_paid=p['not_paid'],
                            fully_reduced=p['fully_reduced'],
                            issued_including_offsets=issued_including_offsets,
                            applicant_directed=paid_to_applicant,
                            eligible_not_paid_bounds=overlap_bounds(n,eligible,p['not_paid']),
                            eligible_without_applicant_payment_bounds=overlap_bounds(n,eligible,without_applicant_payment),
                            conditional_if_all_issued_are_eligible=nesting))
    if len({r['year'] for r in results}) != len(results):
        raise ValueError('Duplicate dividend year')
    return dict(schema='institutional-lab/alaska-pfd-settlement/v1',
                source_sha256=sha256(raw).hexdigest(),snapshots=results,
                bound_order=['minimum','maximum'],
                later_issuance_counts_unlinked=src['later_issuance_counts_unlinked'])


def render(result):
    return json.dumps(result, indent=2, sort_keys=True)+'\n'


if __name__=='__main__':
    print(render(evaluate()),end='')
