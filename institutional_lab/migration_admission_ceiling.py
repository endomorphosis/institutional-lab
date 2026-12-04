"""Opt-in admission ceiling; do not mutate native engine configuration."""

import hashlib

from .integrated_society import IntegratedConfig, IntegratedSocietyWorld


class AdmissionCeilingWorld(IntegratedSocietyWorld):
    """Veto otherwise admissible household arrivals above a persistent ceiling.

    The native quote is pure, and all its denials keep their precedence. This
    does not set a population invariant, change birth slots, or evict residents.
    """

    def __init__(self, seed=0, config=None, *, migration_admission_ceiling=None, **kwargs):
        config = IntegratedConfig() if config is None else config
        if not isinstance(config, IntegratedConfig):
            raise ValueError("IntegratedConfig required")
        if migration_admission_ceiling is not None and (
            type(migration_admission_ceiling) is not int
            or not 0 <= migration_admission_ceiling <= config.group_capacity
        ):
            raise ValueError("migration admission ceiling must be an integer from zero through group_capacity")
        self._migration_admission_ceiling = migration_admission_ceiling
        super().__init__(seed=seed, config=config, **kwargs)
        if migration_admission_ceiling is not None:
            native_opening = self.initial_integrated_state_hash
            payload = f"admission-ceiling/v1:{native_opening}:{migration_admission_ceiling}"
            self.initial_integrated_state_hash = hashlib.sha256(payload.encode("ascii")).hexdigest()

    @property
    def migration_admission_ceiling(self):
        return self._migration_admission_ceiling

    @property
    def effective_migration_admission_ceiling(self):
        hard, policy = self.config.group_capacity, self.migration_admission_ceiling
        return hard if policy is None else min(hard, policy)

    def admission_quote(self, household, destination, payment_sources=None):
        native = super().admission_quote(household, destination, payment_sources)
        if self.migration_admission_ceiling is None or not native["accepted"]:
            return native
        occupied, incoming = len(self.living(group=destination)), len(household)
        limit = self.effective_migration_admission_ceiling
        if occupied + incoming <= limit:
            return native
        return dict(
            accepted=False, reason="policy_capacity",
            horizon=native["horizon"], condition=native["condition"],
            occupied=occupied, incoming=incoming, physical_capacity=self.config.group_capacity,
            admission_ceiling=limit,
        )

    def report(self):
        result = super().report()
        if self.migration_admission_ceiling is not None:
            result["migration_admission_capacity"] = dict(
                configured_ceiling=self.migration_admission_ceiling,
                physical_capacity=self.config.group_capacity,
                effective_ceiling=self.effective_migration_admission_ceiling,
            )
        return result
