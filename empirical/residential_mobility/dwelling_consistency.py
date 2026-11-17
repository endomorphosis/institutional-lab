"""Reuse supplied stable-dwelling facts for an opt-in retrospective diagnostic."""
from dataclasses import replace
from fractions import Fraction as F
from . import observe as o, roster_bounds as r

FIELDS = ('region','state','county')


def _resolve_pair(previous, current):
    # Never reconcile conflicting facts by selecting whichever record came first.
    o.observe_year_apart(previous,current)
    known = {}
    for snapshot in (previous,current):
        for person in snapshot.residents:
            residence = person.residence
            if residence.dwelling is None:
                continue
            facts = known.setdefault(residence.dwelling,{})
            for field in FIELDS:
                value = getattr(residence,field)
                if value is not None:
                    facts[field] = value
    resolved = []
    counts = []
    for snapshot in (previous,current):
        records = []
        filled = {field:0 for field in FIELDS}
        touched = 0
        for person in snapshot.residents:
            residence = person.residence
            facts = known.get(residence.dwelling,{}) if residence.dwelling is not None else {}
            changes = {field:value for field,value in facts.items() if getattr(residence,field) is None}
            if changes:
                touched += 1
                for field in changes:
                    filled[field] += 1
                person = replace(person,residence=replace(residence,**changes))
            records.append(person)
        resolved.append(replace(snapshot,residents=tuple(records)))
        counts.append({'filled_records':touched,'filled_fields':filled})
    o.observe_year_apart(*resolved)  # Revalidate derived records and cross-wave IDs.
    return tuple(resolved), counts


def _assert_nested(before, after):
    """Only compare envelopes when a nonempty resolved cohort is possible."""
    if not after['cohort_size']['nonempty_completion_possible']:
        return
    pairs = [(before['changed_residence_share_bounds'],after['changed_residence_share_bounds'])]
    pairs += [(before['category_share_bounds'][c],after['category_share_bounds'][c]) for c in o.CATS]
    for original, resolved in pairs:
        if not (F(original['lower_share_exact']) <= F(resolved['lower_share_exact'])
                <= F(resolved['upper_share_exact']) <= F(original['upper_share_exact'])):
            raise ArithmeticError('Dwelling fact propagation widened an outer bound')


def evaluate(previous, current):
    original = r.bounds(previous,current)
    pair, counts = _resolve_pair(previous,current)
    resolved = r.bounds(*pair)
    _assert_nested(original,resolved)
    return {'schema':'institutional-lab/modeled-dwelling-consistency/v1',
            'supplied_metadata_bounds':original,'propagated_metadata_bounds':resolved,
            'propagation':{'previous':counts[0],'current':counts[1]},
            'scope':'Opt-in retrospective diagnostic using only nonmissing geography already '
                    'supplied for the exact same stable dwelling identifier in these two rosters. '
                    'Conflicts are rejected before propagation; original snapshots are unchanged. '
                    'No inferred identifiers, birthdays, map lookups, probabilities or new source '
                    'facts. Stable dwelling identity/geography is a caller assumption, not '
                    'independently verified. Current-wave facts may fill prior-wave fields, so '
                    'this is not a prospective predictor. Conservative pooled completion bounds '
                    'remain conditional on nonempty eligible cohorts; no imputation of unknown '
                    'values, automatic benchmark export, sampling interval or causal conclusion.'}
