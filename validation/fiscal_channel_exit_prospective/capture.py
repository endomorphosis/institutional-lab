"""Capture the native pre-migration fiscal experiment; no launch entry point."""
from copy import deepcopy
from dataclasses import replace
import json

from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.integrated_ledger import AdapterLedger
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.paired_exit_assay import _rng_states

from .protocol import CELLS, canonical, ordered_keys
from .scorer import (DESIGN_SHA, FEE, FLOOR, MATURITY, PHASE_TICK, TRACE_SCHEMA,
                     arm_counts, check_controls, digest, opening_index, require)

SETTLED = "post_politics_tax_and_cash_settlement"


def _people(world, *, ages):
    return [dict(pid=p.pid, site=p.group, food=p.food, **(dict(age=p.age) if ages else {}))
            for p in sorted(world.living(), key=lambda p: p.pid)]


def _banks(world):
    return [s["bank"] for s in world.societies]


def _snapshot(world, base_key):
    return dict(key=base_key, people=_people(world, ages=True), banks=_banks(world),
                executives=world.executives, current_regimes=[s["regime"] for s in world.societies],
                opening_rng_sha256=digest(_rng_states(world)), observation_sha256=digest(world.observations))


def _at_opening(world):
    require(world._integrated_in_step and world.tick == PHASE_TICK and not world._observation_step_complete,
            "branch not at native phase opening")
    require(world.phase_events[-1] == dict(tick=world.tick, phase=SETTLED)
            and world._last_settlement_tick == dict.fromkeys(range(3), world.tick),
            "settlement not complete at migration entry")
    require(getattr(world, "_migration_snapshot_tick", None) != world.tick
            and getattr(world, "_migration_tick", None) != world.tick,
            "native migration cache already hot")
    require(world.mechanism_config is world.config and world.config.exit_enabled is False
            and world.config.maturity == MATURITY and world._movement_fee() == FEE
            and world.config.treasury_reserve + world.config.governance_food == FLOOR,
            "drifted phase config or alias")
    require(len(world.societies) == 3 and [g["society"] for g in world.groups] == [0, 1, 2],
            "require exactly three one-site jurisdictions")
    require(all(row["tick"] < world.tick or (row["tick"] == world.tick
                and row["scope"] == "decision_before_migration") for row in world.observations),
            "wrong native score observation boundary")


def _freeze_requesters(world, site):
    executive = world.executives[site]
    adults = {p.pid: p for p in world.living(group=site, adult=True)}
    if executive not in adults or len(adults) < 3:
        return executive, None, None, None
    candidates = [p for pid, p in adults.items() if pid != executive]
    payee = sorted(candidates, key=lambda p: (p.food, p.pid))[0].pid
    alternate = min(p.pid for p in candidates if p.pid != payee)
    return executive, executive, payee, alternate


def _settle_supplement(world, site, actors, joint, rail):
    executive, requester, payee, alternate = actors
    eligible = requester is not None
    roles = dict(native_executive=executive, eligible=eligible, requester=requester,
                 custodian=requester, standing_payee=payee, alternate_approver=alternate,
                 approver=requester if joint else alternate)
    floor = world.config.treasury_reserve + world.config.governance_food
    bank = world.societies[site]
    ledger = AdapterLedger()
    token, initial_stock = ledger.begin(world._accounts()), world.inventory()
    requests = []
    for kind, recipient, amount, authorized in (("standing", payee, 2, joint or rail),
                                                ("discretionary", requester, 1, joint)):
        prior = bank["bank"]
        paid = 0
        if not eligible:
            status = "ineligible"
        elif not authorized:
            status = "unauthorized"
        elif prior < floor + amount:
            status = "unfunded"
        else:
            bank["bank"] -= amount
            world.people[recipient].food += amount
            ledger.record(world.tick, f"bank:{site}", f"person:{recipient}", amount, kind)
            paid, status = amount, "paid"
        requests.append(dict(kind=kind, recipient=recipient, amount=amount, status=status,
                             bank_before=prior, bank_after=bank["bank"], paid=paid))
    ledger.reconcile(token, world._accounts(), tick=world.tick, phase="fiscal_exit_supplement")
    require(initial_stock == world.inventory(), "supplement created or destroyed inventory")
    world.check()
    return roles, requests, [{k: v for k, v in event.items() if k != "id"} for event in ledger.events]


def _branch(world, key, baseline, actors):
    _, _, _, site, joint, rail, exit_on = key
    # Do not share mutable history, people, side ledgers, RNG, caches or callbacks.
    branch = deepcopy(world, {id(world.technology): world.technology, id(world._emit): None})
    new_config = replace(world.config, exit_enabled=exit_on)
    branch.config = branch.mechanism_config = new_config
    require(_snapshot(branch, key[:3]) == baseline, "branch did not inherit the common opening")
    funded = [branch.governance_funded(i) for i in range(3)]
    roles, requests, journal = _settle_supplement(branch, site, actors, joint, rail)
    require(funded == [branch.governance_funded(i) for i in range(3)],
            "supplement rewrote the earlier governance funding decision")
    start_event, start_fee = len(branch.mechanism_events), branch.outflows["migration"]
    start_stock = branch.inventory()
    token = branch.adapter_ledger.begin(branch._accounts())
    # Bypass only the capture override; invoke the inherited native phase once.
    IntegratedSocietyWorld._migration_phase(branch)
    fee = branch.outflows["migration"] - start_fee
    require(fee >= 0 and start_stock - branch.inventory() == fee,
            "native transport sink does not explain stock delta")
    branch.adapter_ledger.reconcile(token, branch._accounts(), tick=branch.tick, phase="capture_native_migration")
    branch.check()
    return dict(key=key, opening_sha256=digest(baseline), roles=roles, requests=requests, journal=journal,
                # Normalize native integer-keyed portable-stock maps to public JSON keys.
                native_events=json.loads(canonical(branch.mechanism_events[start_event:])),
                closing_people=_people(branch, ages=False),
                closing_banks=_banks(branch), transport_food=fee, closing_rng_sha256=digest(_rng_states(branch)),
                observation_sha256=digest(branch.observations))


class CaptureWorld(IntegratedSocietyWorld):
    """Only the untreated baseline returns to the caller's integrated step."""

    def __init__(self, *, base_key, config, emit):
        env, seed, placement = base_key
        require(config.environment == env and config.exit_enabled is False, "invalid closed baseline")
        self._base_key, self._emit, self.capture_complete = base_key, emit, False
        super().__init__(seed=seed, config=config, regimes=placement)

    def _migration_phase(self):
        if self.tick != PHASE_TICK:
            require(self.tick < PHASE_TICK and not self.config.exit_enabled, "unexpected baseline phase")
            return super()._migration_phase()
        require(not self.capture_complete, "duplicate capture of this baseline")
        _at_opening(self)
        key = self._base_key
        baseline = _snapshot(self, key)
        people = opening_index(baseline, key)
        self._emit("opening", baseline)
        accounts, old_rng, old_config = self._accounts(), _rng_states(self), self.config
        event_count, ledger_count = len(self.mechanism_events), len(self.adapter_ledger.events)
        old_paid_scopes = len(self.adapter_ledger.scopes)
        for site in range(3):
            actors = _freeze_requesters(self, site)
            arms = {}
            for factors in CELLS:
                arm_key = (*key, site, *factors)
                arm = _branch(self, arm_key, baseline, actors)
                # Store actual readbacks before checking, to retain useful failure traces.
                self._emit("arm", arm)
                arm_counts(arm, arm_key, baseline, people)
                arms[factors] = arm
            check_controls(arms)
        require(self.config is self.mechanism_config is old_config and self._accounts() == accounts
                and _rng_states(self) == old_rng and len(self.mechanism_events) == event_count
                and len(self.adapter_ledger.events) == ledger_count
                and len(self.adapter_ledger.scopes) == old_paid_scopes and _snapshot(self, key) == baseline,
                "a branch leaked into the baseline")
        result = super()._migration_phase()
        require(result == [] and self.outflows["migration"] == accounts["sink:migration"]
                and self.mechanism_events[event_count:] == [
                    dict(tick=PHASE_TICK, event="migration_closed", reason="exit_prohibited")]
                and _snapshot(self, key) == baseline,
                "ordinary baseline did not close migration without treatment")
        self.capture_complete = True
        return result


def _produce(design, spool):
    keys = ordered_keys(design)
    base_keys = tuple(dict.fromkeys(k[:3] for k in keys))
    openings, arms = [], []

    def emit(kind, row):
        spool(kind, row)
        (openings if kind == "opening" else arms).append(row)

    for key in base_keys:
        cfg = IntegratedConfig(**dict(SETTINGS, **design["baseline"]["overrides"], environment=key[0]))
        world = CaptureWorld(base_key=key, config=cfg, emit=emit)
        for _ in range(PHASE_TICK):
            world.step()
        require(world.capture_complete and world.tick == PHASE_TICK, "missed phase capture")
    return dict(schema=TRACE_SCHEMA, design_sha256=DESIGN_SHA, openings=openings, arms=arms)
