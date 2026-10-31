"""Exact neutral claim/settlement substrate, not an institutional optimizer.

Food remains indivisible. Claim fractions are conserved rights, not extra food;
only complete common-denominator dividend blocks are paid. Unrepresentable cash
stays uncommitted in the bank, while a dormant slot's representable payment moves
into a separate real-food escrow. No private inheritance of ordinary food is added.
"""
from dataclasses import dataclass, replace
from fractions import Fraction
from math import lcm


def _fraction(value, name, *, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, Fraction)):
        raise ValueError(name + ' must be an integer or Fraction')
    result = Fraction(value)
    if result < 0 or (positive and not result):
        raise ValueError(name + ' must be ' + ('positive' if positive else 'nonnegative'))
    return result


def _integer(value, name):
    if type(value) is not int or value < 0:
        raise ValueError(name + ' must be a nonnegative integer')
    return value


@dataclass(frozen=True)
class ClaimSlot:
    """A conserved claim identity; merging heirs never merges or creates slots."""
    slot_id: int
    fraction: Fraction
    founder: int
    beneficiary: int | None
    succession_anchor: int | None = None

    def __post_init__(self):
        _integer(self.slot_id, 'slot_id')
        _integer(self.founder, 'founder')
        if self.beneficiary is not None:
            _integer(self.beneficiary, 'beneficiary')
        anchor = self.founder if self.succession_anchor is None else self.succession_anchor
        _integer(anchor, 'succession_anchor')
        object.__setattr__(self, 'fraction', _fraction(self.fraction, 'fraction', positive=True))
        object.__setattr__(self, 'succession_anchor', anchor)


@dataclass(frozen=True)
class ClaimBook:
    group: int
    slots: tuple[ClaimSlot, ...]

    def __post_init__(self):
        _integer(self.group, 'group')
        slots = tuple(self.slots)
        if not slots or any(not isinstance(slot, ClaimSlot) for slot in slots):
            raise ValueError('nonempty ClaimSlot tuple required')
        if len({slot.slot_id for slot in slots}) != len(slots):
            raise ValueError('duplicate claim slot')
        if sum((slot.fraction for slot in slots), Fraction()) != 1:
            raise ValueError('claim fractions must sum exactly to one')
        object.__setattr__(self, 'slots', slots)

    @property
    def denominator_block(self):
        return lcm(*(slot.fraction.denominator for slot in self.slots))

    def allocation(self, available):
        """Representable block and exact per-slot integer payments; no debt."""
        _integer(available, 'available')
        paid = available // self.denominator_block * self.denominator_block
        amounts = {slot.slot_id: int(paid * slot.fraction) for slot in self.slots}
        if sum(amounts.values()) != paid:
            raise RuntimeError('claim block arithmetic failed')
        return paid, amounts, available - paid


def nearest_living_descendant(people, ancestor):
    """Breadth-first generations, then PID. Never invent an unrelated fallback."""
    frontier, seen = [ancestor], {ancestor}
    while frontier:
        children = sorted(p.pid for p in people.values()
                          if p.pid not in seen and any(parent in frontier for parent in p.parents))
        living = [pid for pid in children if people[pid].alive]
        if living:
            return living[0]
        seen.update(children)
        frontier = children
    return None


class FinanceMixin:
    """World hooks called only after actual meals/mortality/birth obligations.

    The caller supplies a bank-debit/person-credit ``_transfer_food``, complete
    personal flow recording, and signed ``operating_budgets``. This latter ledger
    is a net physical resource-surplus allowance, NOT corporate profit. A funded
    administrative package enables settlement; it does not imply competence,
    coercion, protection or an incentive optimum.
    """
    def initialize_claims(self, claimants_by_site=None):
        if getattr(self, 'claim_books', None):
            raise ValueError('claim identities may be initialized only once')
        if claimants_by_site is None:
            claimants_by_site = [tuple(p.pid for p in sorted(
                self.living(group=gi, adult=True), key=lambda p: p.pid)[:4])
                for gi in range(len(self.groups))]
        if len(claimants_by_site) != len(self.groups):
            raise ValueError('one claimant tuple per site required')
        books = []
        for gi, claimants in enumerate(claimants_by_site):
            if len(claimants) != 4 or len(set(claimants)) != 4:
                raise ValueError('first assay requires four distinct quarter claimants per site')
            for pid in claimants:
                p = self.people.get(pid)
                if type(pid) is not int or p is None or not p.alive or p.group != gi or p.age < self.config.maturity:
                    raise ValueError('initial claimant must be a living local adult')
            books.append(ClaimBook(gi, tuple(ClaimSlot(i, Fraction(1, 4), pid, pid)
                                            for i, pid in enumerate(claimants))))
        self.claim_books = books
        self.claim_escrow = [{slot.slot_id: 0 for slot in book.slots} for book in books]
        self._initial_claim_fractions = [
            {slot.slot_id: (slot.fraction, slot.founder) for slot in book.slots} for book in books]
        self._last_settlement_tick = {}
        self.check_claims()

    def _update_claim_succession(self):
        for gi, book in enumerate(self.claim_books):
            slots = []
            for slot in book.slots:
                beneficiary = slot.beneficiary
                if beneficiary is not None and self.people[beneficiary].alive:
                    successor, anchor = beneficiary, slot.succession_anchor
                else:
                    anchor = beneficiary if beneficiary is not None else slot.succession_anchor
                    successor = nearest_living_descendant(self.people, anchor)
                if successor != beneficiary:
                    self._mevent('claim_succession', group=gi, slot_id=slot.slot_id,
                        previous=beneficiary, beneficiary=successor, anchor=anchor,
                        fraction=str(slot.fraction),
                        reason='nearest_living_descendant' if successor is not None else 'dormant_no_descendant')
                updated = replace(slot, beneficiary=successor, succession_anchor=anchor)
                # Food escrow is released only to an actually living valid successor.
                amount = self.claim_escrow[gi][slot.slot_id]
                if successor is not None and amount:
                    self.claim_escrow[gi][slot.slot_id] = 0
                    self.people[successor].food += amount
                    self._pflow(successor, 'claim_escrow_release', credit=amount,
                                group=gi, slot_id=slot.slot_id, transfer_cost=0)
                    self._mevent('claim_escrow_release', group=gi, slot_id=slot.slot_id,
                        pid=successor, amount=amount, destination_group=self.people[successor].group,
                        transfer_cost=0, source='food_escrow_not_bank')
                slots.append(updated)
            self.claim_books[gi] = ClaimBook(gi, tuple(slots))
        self.check_claims()

    def _settle_residuals(self):
        """Stipend, chosen diversion, rebate, then claim blocks; no overdraft.

        An announced rebate is a TOTAL per-site budget, not a per-household grant.
        This is execution of an explicit action, not endogenous policy selection.
        """
        reserve = _integer(self.mechanism_config.liquidity_reserve, 'liquidity_reserve')
        # Preflight every action before modifying any site's balances.
        for action in self.mechanism_actions:
            if type(action.get('rebate')) is not int or action['rebate'] not in (0, 1, 2):
                raise ValueError('rebate must be zero, one or two')
            if type(action.get('divert')) is not bool:
                raise ValueError('divert must be bool')
        if len(self.mechanism_actions) != len(self.groups):
            raise ValueError('one settlement action per site required')
        if len(self.operating_budgets) != len(self.groups) or any(
                type(value) is not int for value in self.operating_budgets):
            raise ValueError('one signed integer resource-surplus allowance per site required')
        if any(self._last_settlement_tick.get(gi) == self.tick for gi in range(len(self.groups))):
            raise RuntimeError('settlement already executed this tick')
        self._update_claim_succession()
        for gi, book in enumerate(self.claim_books):
            self._last_settlement_tick[gi] = self.tick
            si = self.groups[gi]['society']
            bank_before = self.societies[si]['bank']
            budget_before = self.operating_budgets[gi]
            liquid_available = max(0, bank_before - reserve)
            available_before = min(liquid_available, max(0, budget_before))
            available = available_before
            action = self.mechanism_actions[gi]
            if not self.governance_funded(gi):
                self._mevent('settlement_skipped', group=gi, reason='unfunded_governance',
                    bank=bank_before, available=available, liquid_available=liquid_available,
                    reserve=reserve, budget_before=budget_before, budget_allocated=0,
                    budget_after=budget_before,
                    allowance_scope='net physical resource-surplus allowance; not corporate profit',
                    rebate_announced=action['rebate'], diversion_announced=action['divert'])
                continue
            executive = self.executives[gi]
            p = self.people.get(executive)
            executive_valid = p is not None and p.alive and p.group == gi and p.age >= self.config.maturity
            stipend = min(1, available) if executive_valid else 0
            if stipend:
                self._transfer_food(gi, executive, stipend, 'executive_stipend')
                available -= stipend
            actor_authorized = 'divert_actor' not in action or action['divert_actor'] == executive
            diversion = min(1, available) if action['divert'] and executive_valid and actor_authorized else 0
            if diversion:
                self._transfer_food(gi, executive, diversion, 'executive_diversion')
                available -= diversion
                observed = bool(self.mechanism_config.audit_effective)
                if observed:
                    self.pending_removals[gi] = dict(pid=executive, effective_tick=self.tick + 1)
                self._mevent('diversion_observation', group=gi, pid=executive, amount=diversion,
                    observed=observed, removal_due_tick=self.tick + 1 if observed else None,
                    funded=True, direct_energy=0, direct_material=0)
            households = sorted((tuple(h) for h in self.households(gi)
                                 if h and executive not in h and self.people[h[0]].alive),
                                key=lambda h: h[0])
            rebate = min(action['rebate'], available) if households else 0
            if households:
                offset = (self.tick + gi) % len(households)
                households = households[offset:] + households[:offset]
            for i in range(rebate):
                household = households[i % len(households)]
                self._transfer_food(gi, household[0], 1, 'resident_rebate',
                                    household=list(household), announced=action['rebate'])
            available -= rebate
            block, amounts, remainder = book.allocation(available)
            paid, escrowed = 0, 0
            for slot in book.slots:
                amount = amounts[slot.slot_id]
                if not amount:
                    continue
                if slot.beneficiary is None:
                    self.societies[si]['bank'] -= amount
                    self.claim_escrow[gi][slot.slot_id] += amount
                    escrowed += amount
                    self._mevent('dividend_escrow', group=gi, slot_id=slot.slot_id,
                        amount=amount, beneficiary=None, fraction=str(slot.fraction),
                        actual_beneficiary_receipt=False)
                else:
                    self._transfer_food(gi, slot.beneficiary, amount, 'dividend',
                        slot_id=slot.slot_id, fraction=str(slot.fraction),
                        destination_group=self.people[slot.beneficiary].group, transfer_cost=0)
                    paid += amount
            allocated = stipend + diversion + rebate + block
            if allocated > available_before:
                raise RuntimeError('settlement exceeded its funded allowance')
            # Escrow ALLOCATION withdraws allowance exactly once; eventual release
            # is an existing asset transfer and never withdraws it a second time.
            self.operating_budgets[gi] -= allocated
            self._mevent('residual_settlement', group=gi, bank_before=bank_before,
                reserve=reserve, liquid_available=liquid_available,
                available_before=available_before, budget_before=budget_before,
                budget_allocated=allocated, budget_after=self.operating_budgets[gi],
                allowance_scope='net physical resource-surplus allowance; not corporate profit',
                stipend=stipend, diversion_announced=action['divert'], diversion_paid=diversion,
                rebate_announced=action['rebate'], rebate_paid=rebate,
                dividend_block=block, dividends_paid=paid, dividends_escrowed=escrowed,
                rounding_remainder_retained=remainder, remainder_is_debt=False,
                bank_after=self.societies[si]['bank'],
                liquidity_shortfall=max(0, reserve-bank_before))
        self.check_claims()

    def check_claims(self):
        if not hasattr(self, '_initial_claim_fractions'):
            return True
        if len(self.claim_books) != len(self.groups) or len(self.claim_escrow) != len(self.groups):
            raise RuntimeError('claim book/site mismatch')
        for gi, book in enumerate(self.claim_books):
            if book.group != gi:
                raise RuntimeError('claim book group mismatch')
            if {s.slot_id: (s.fraction, s.founder) for s in book.slots} != self._initial_claim_fractions[gi]:
                raise RuntimeError('claim identity/fraction conservation failed')
            if sum(s.fraction for s in book.slots) != 1:
                raise RuntimeError('claim fractions no longer sum to one')
            escrow = self.claim_escrow[gi]
            if set(escrow) != {s.slot_id for s in book.slots}:
                raise RuntimeError('food escrow slot mismatch')
            if any(type(amount) is not int or amount < 0 for amount in escrow.values()):
                raise RuntimeError('invalid claim food escrow')
            if any(s.beneficiary is not None and s.beneficiary not in self.people for s in book.slots):
                raise RuntimeError('unknown claim beneficiary')
            for slot_id, actual in escrow.items():
                expected = sum(e['amount'] * (1 if e['event']=='dividend_escrow' else -1)
                    for e in self.mechanism_events
                    if e['event'] in ('dividend_escrow','claim_escrow_release')
                    and e['group']==gi and e['slot_id']==slot_id)
                if actual != expected:
                    raise RuntimeError('claim food escrow ledger imbalance')
        return True

    def claim_report(self):
        self.check_claims()
        return dict(schema='institutional-lab/residual-claim-slots/v1',
            scope='synthetic conserved claims, separate from ordinary food estates and equipment access',
            succession='nearest-generation living descendant, PID tie; otherwise dormant, no unrelated fallback',
            payout='complete common-denominator integer blocks; remainder retained, not debt',
            sites=[dict(group=book.group, denominator_block=book.denominator_block,
                slots=[dict(slot_id=s.slot_id,fraction=str(s.fraction),founder=s.founder,
                    beneficiary=s.beneficiary,succession_anchor=s.succession_anchor,
                    food_escrow=self.claim_escrow[book.group][s.slot_id]) for s in book.slots])
                for book in self.claim_books])


# All objective functions read the SAME actual-receipt sequence. They simulate
# nothing and never add consumption to receipt-based owner/executive objectives.
def _objective_inputs(horizon, delta, first_tick):
    if type(horizon) is not int or horizon < 1:
        raise ValueError('horizon must be a positive integer')
    if type(first_tick) is not int:
        raise ValueError('first_tick must be integer')
    delta = _fraction(delta, 'delta')
    if delta > 1:
        raise ValueError('delta must not exceed one')
    return delta


def _flow_kind(row):
    # Canonical world events take precedence over subtype metadata. Personal-flow
    # wrappers may carry kind='dividend' plus credit/debit but are NOT another
    # dividend receipt. Kind-only synthetic normalized inputs remain supported.
    return row.get('event', row.get('kind'))


def _amount(row):
    return _fraction(row['amount'], 'receipt amount')


def _weighted_rows(receipts, horizon, delta, first_tick):
    for row in receipts:
        tick = row.get('tick')
        if type(tick) is not int:
            raise ValueError('receipt tick must be integer')
        offset = tick-first_tick
        if 0 <= offset < horizon:
            yield row, delta ** offset


def resident_value(receipts, pid, *, horizon, terminal_food=0, terminal_alive=True,
                   delta=Fraction(19,20), stock_weight=Fraction(1,4), first_tick=1):
    """Consumption plus terminal personal stock exactly once; dead stock is zero."""
    delta = _objective_inputs(horizon, delta, first_tick)
    stock_weight = _fraction(stock_weight, 'stock_weight')
    terminal_food = _fraction(terminal_food, 'terminal_food')
    if type(terminal_alive) is not bool:
        raise ValueError('terminal_alive must be bool')
    consumed = sum((weight*_amount(row) for row,weight in _weighted_rows(receipts,horizon,delta,first_tick)
                    if row.get('pid')==pid and _flow_kind(row) in ('consumption','meal')), Fraction())
    return consumed + delta**horizon * stock_weight * (terminal_food if terminal_alive else 0)


def _cost_exposure(row, group=None, slot_id=None):
    """Attribute explicit financing only to the issuer actually financed.

    ``group`` on a claimant_cost is the target issuer, not the donor's residence
    or other assets. The exposure list contains ONLY that person's slots in that
    issuer. This divides one real contribution across those slots, never across
    unrelated issuers. Personal meals/moving costs are not investment here.
    """
    issuer = row.get('group')
    if type(issuer) is not int or issuer < 0:
        raise ValueError('claimant financing cost requires an explicit target issuer')
    claims = row.get('claims')
    if claims is None:
        # An explicitly identified single issuer/slot is also an exact attribution.
        if slot_id is not None and row.get('slot_id') is None:
            raise ValueError('slot attribution requires issuer claim exposure')
        return Fraction(int((group is None or issuer == group)
                            and (slot_id is None or row.get('slot_id') == slot_id)))
    if not claims:
        raise ValueError('claimant financing cost requires nonempty issuer exposure')
    weighted = []
    seen = set()
    for claim in claims:
        if claim['group'] != issuer:
            raise ValueError('financing costs cannot be allocated to another issuer')
        key = (claim['group'], claim['slot_id'])
        if key in seen:
            raise ValueError('duplicate claim exposure')
        seen.add(key)
        value = claim['fraction']
        if isinstance(value, str):
            value = Fraction(value)
        fraction = _fraction(value, 'claim exposure', positive=True)
        weighted.append((claim, fraction))
    if group is not None and group != issuer:
        return Fraction()
    selected = sum((f for c,f in weighted if slot_id is None or c['slot_id']==slot_id), Fraction())
    return selected / sum((f for _,f in weighted), Fraction())


def owner_value(receipts, *, horizon, group=None, owner_ids=None,
                delta=Fraction(19,20), first_tick=1):
    """Issuer-net residual return, NOT the beneficiary's overall net welfare.

    Add actual dividend/released-escrow receipts and subtract only explicit direct
    financing paid by a claimant to THAT issuer. ``claimant_cost.group`` is the
    financed issuer; its contemporaneous ``claims`` list contains only that
    person's slots in that issuer. Attribution divides the contribution once
    among those slots. Personal meals/movement expenses are not investment and
    are excluded; a donor's other issuers are never charged for this financing.
    ``owner_ids`` optionally limits actual people. No consumption, intermediate
    rebates, stipends, pending escrow or treasury value is added to dividends.
    Use ``gross_owner_value`` to expose actual dividend flows before financing.
    """
    delta = _objective_inputs(horizon, delta, first_tick)
    owners = None if owner_ids is None else set(owner_ids)
    total = Fraction()
    for row,weight in _weighted_rows(receipts,horizon,delta,first_tick):
        if owners is not None and row.get('pid') not in owners:
            continue
        kind = _flow_kind(row)
        if kind in ('dividend','claim_escrow_release'):
            if group is None or row.get('group') == group:
                total += weight*_amount(row)
        elif kind=='claimant_cost':
            total -= weight*_amount(row)*_cost_exposure(row,group=group)
    return total


def gross_owner_value(receipts, *, horizon, group=None, owner_ids=None,
                      delta=Fraction(19,20), first_tick=1):
    """Actual paid dividend/escrow-release flows, before issuer financing costs."""
    rows = [row for row in receipts if _flow_kind(row) in ('dividend','claim_escrow_release')]
    return owner_value(rows,horizon=horizon,group=group,owner_ids=owner_ids,
                       delta=delta,first_tick=first_tick)


def claim_slot_value(receipts, group, slot_id, *, horizon, delta=Fraction(19,20), first_tick=1):
    """A slot's issuer-net return, not all receipts/costs of its actual heir."""
    delta = _objective_inputs(horizon, delta, first_tick)
    total = Fraction()
    for row,weight in _weighted_rows(receipts,horizon,delta,first_tick):
        kind = _flow_kind(row)
        if kind in ('dividend','claim_escrow_release'):
            if row.get('group')==group and row.get('slot_id')==slot_id:
                total += weight*_amount(row)
        elif kind=='claimant_cost':
            total -= weight*_amount(row)*_cost_exposure(row,group=group,slot_id=slot_id)
    return total


def executive_value(receipts, pid, *, horizon, delta=Fraction(19,20), first_tick=1):
    """Actual stipend/diversion income only, including actual death/removal effects."""
    delta = _objective_inputs(horizon, delta, first_tick)
    return sum((weight*_amount(row) for row,weight in _weighted_rows(receipts,horizon,delta,first_tick)
        if row.get('pid')==pid and _flow_kind(row) in ('executive_stipend','executive_diversion')), Fraction())
