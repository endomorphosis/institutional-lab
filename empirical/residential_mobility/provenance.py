"""Fail-closed provenance envelope; reuse, never replace, endpoint observation.

Evidence references are declarations, not authenticated evidence or proof that a
model's calendar/geography is empirically justified. No tick conversion exists.
"""
from dataclasses import asdict, dataclass
from datetime import date
import hashlib
import json

from .observe import Snapshot, aggregate_observations


@dataclass(frozen=True)
class Provenance:
    source_reference: str
    clock_basis: str
    clock_reference: str
    dwelling_basis: str
    geography_reference: str
    population_reference: str

    def __post_init__(self):
        for field in ('source_reference', 'clock_reference', 'geography_reference',
                      'population_reference'):
            value = getattr(self, field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError('nonempty provenance references required')
        if self.clock_basis not in ('native_calendar', 'assumed_tick_mapping', 'unknown'):
            raise ValueError('unsupported clock basis')
        if self.dwelling_basis not in ('stable_physical_dwelling', 'assumed_site_mapping', 'unknown'):
            raise ValueError('unsupported dwelling basis')


def snapshot_digest(snapshot):
    """Order-independent content hash, including dates, coverage and missing facts."""
    if not isinstance(snapshot, Snapshot):
        raise ValueError('Snapshot required')
    value = asdict(snapshot)
    value['residents'] = sorted(value['residents'], key=lambda row: row['person'])
    def encode(value):
        if type(value) is date:
            return value.isoformat()
        raise TypeError('unsupported snapshot value')
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    default=encode).encode()).hexdigest()


def audit_bundle(snapshot_pairs, *, provenance, benchmark_use):
    """Observe compatible declared inputs, otherwise refuse without conversions.

    A successful gate is only a declaration-level readiness result. Existing
    monthly/coverage/age completeness rules remain necessary for export.
    """
    if not isinstance(provenance, Provenance):
        raise ValueError('explicit Provenance required')
    if benchmark_use not in ('not_used_for_tuning_declared', 'used_for_tuning', 'unknown'):
        raise ValueError('Declare benchmark_use explicitly')
    pairs = list(snapshot_pairs)
    if not pairs:
        raise ValueError('at least one pair required')
    hashes = []
    for pair in pairs:
        if not isinstance(pair, (tuple, list)) or len(pair) != 2:
            raise ValueError('pairs of Snapshot records required')
        hashes.append([snapshot_digest(s) for s in pair])
    blockers = []
    if provenance.clock_basis != 'native_calendar':
        blockers.append('native calendar required; tick-to-year conversion refused')
    if provenance.dwelling_basis != 'stable_physical_dwelling':
        blockers.append('stable physical dwellings required; site/household substitution refused')
    result = dict(schema='endpoint_provenance_v1', provenance=asdict(provenance),
                  snapshot_sha256=hashes, provenance_blockers=blockers,
                  observation=None, evaluator_payload=None,
                  evidence_status='caller_declared_not_authenticated',
                  scientific_validity_established=False,
                  institutional_exit_identified=False)
    if blockers:
        return result
    observation = aggregate_observations(pairs, benchmark_use=benchmark_use)
    result['observation'] = observation
    result['evaluator_payload'] = observation['evaluator_payload']
    return result
