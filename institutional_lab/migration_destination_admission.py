"""Opt-in receiving-site limits, separate from physical capacity and regime."""

import hashlib
import json

from .integrated_society import IntegratedConfig, IntegratedSocietyWorld


class DestinationAdmissionWorld(IntegratedSocietyWorld):
    """Add an ordered three-site vector of persistent admission-only ceilings.

    None at a site means there is no additional ceiling there. A native
    rejection always takes precedence. No changes to the migration queue,
    demography rules, physical capacity, or default integrated behavior.
    """

    def __init__(self, seed=0, config=None, *, destination_admission_ceilings=None, **kwargs):
        config = IntegratedConfig() if config is None else config
        if not isinstance(config, IntegratedConfig):
            raise ValueError("IntegratedConfig required")
        if destination_admission_ceilings is None:
            ceilings = (None, None, None)
        else:
            if not isinstance(destination_admission_ceilings, (list, tuple)) or len(destination_admission_ceilings) != 3:
                raise ValueError("destination admission ceilings must have exactly three site entries")
            ceilings = tuple(destination_admission_ceilings)
            if any(v is not None and (type(v) is not int or not 0 <= v <= config.group_capacity) for v in ceilings):
                raise ValueError("each destination admission ceiling must be None or an integer from zero to group capacity")
        self._destination_admission_ceilings = ceilings
        super().__init__(seed=seed, config=config, **kwargs)
        if any(v is not None for v in ceilings):
            payload = json.dumps(["destination-admission/v1", self.initial_integrated_state_hash, ceilings],
                                 separators=(",", ":")).encode("ascii")
            self.initial_integrated_state_hash = hashlib.sha256(payload).hexdigest()

    @property
    def destination_admission_ceilings(self):
        return self._destination_admission_ceilings

    def effective_destination_admission_ceiling(self, destination):
        if type(destination) is not int or not 0 <= destination < len(self.destination_admission_ceilings):
            raise ValueError("invalid destination site")
        rule = self.destination_admission_ceilings[destination]
        hard = self.config.group_capacity
        return hard if rule is None else min(hard, rule)

    def admission_quote(self, household, destination, payment_sources=None):
        native = super().admission_quote(household, destination, payment_sources)
        if not native["accepted"] or self.destination_admission_ceilings[destination] is None:
            return native
        occupied, incoming = len(self.living(group=destination)), len(household)
        limit = self.effective_destination_admission_ceiling(destination)
        if occupied + incoming <= limit:
            return native
        return dict(accepted=False, reason="policy_capacity", horizon=native["horizon"],
                    condition=native["condition"], occupied=occupied, incoming=incoming,
                    physical_capacity=self.config.group_capacity, admission_ceiling=limit)

    def report(self):
        result = super().report()
        if any(v is not None for v in self.destination_admission_ceilings):
            result["migration_destination_admission_capacity"] = dict(
                site_order=list(range(len(self.destination_admission_ceilings))),
                configured_ceilings=list(self.destination_admission_ceilings),
                physical_capacity=self.config.group_capacity,
                effective_ceilings=[self.effective_destination_admission_ceiling(i)
                                    for i in range(len(self.destination_admission_ceilings))],
            )
        return result
