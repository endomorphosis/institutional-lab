"""Neutral, funded household exit with an explicitly one-tick admission quote.

This is a synthetic bounded-rational interface, not a free-exit guarantee or an
optimal forecast. It never mutates old engines, generates food, or moves public
capital. Household custody is unique and deterministic; a second parent is not
forced to accompany the guardian. All quantities paid are integer food units.
"""
from collections import defaultdict
from copy import deepcopy
from fractions import Fraction as F

from .circular_resources import ResourceOrder, ResourcePlan, begin_tick, quote_plan
from .circular_recruitment import exact_json


def _ceil(value):
    return (value.numerator + value.denominator - 1) // value.denominator


class MigrationMixin:
    """Methods for the opt-in v17 mechanism world only.

    Main-world transaction logging supplies `_mevent` and `_pflow`; observations
    are completed person/receipt rows, not site stock divided by a changing roster.
    The mixin never writes those observation rows or calls a random generator.
    """

    def households(self, site):
        """Adult first, followed by uniquely assigned co-resident dependents.

        Guardian is the lowest-PID living adult co-resident parent. Children with
        no such parent cannot apply alone. Another living parent is a separate
        voluntary applicant, not an implicitly conscripted household member.
        """
        people = sorted(self.living(group=site), key=lambda p: p.pid)
        adults = {p.pid: p for p in people if p.age >= self.config.maturity}
        dependents = defaultdict(list)
        for child in people:
            if child.age >= self.config.maturity:
                continue
            parents = sorted(pid for pid in child.parents if pid in adults)
            if parents:
                dependents[parents[0]].append(child.pid)
        return [tuple([pid] + dependents[pid]) for pid in sorted(adults)]

    def _migration_claimholder(self, pid):
        for book in getattr(self, 'claim_books', ()):
            slots = book.slots.values() if isinstance(book.slots, dict) else book.slots
            if any(slot.beneficiary == pid for slot in slots):
                return True
        return False

    def _migration_class(self, pid):
        return (self._migration_claimholder(pid), pid in getattr(self, 'executives', ()))

    def migration_score(self, site, applicant_class):
        """Exact trailing12 person-tick score, unavailable without matched data."""
        start = max(1, self.tick - 11)
        observations = (self._migration_observation_snapshot
            if getattr(self, '_migration_snapshot_tick', None) == self.tick
            else getattr(self, 'observations', ()))
        rows = [r for r in observations
                if start <= r['tick'] <= self.tick and r['group'] == site
                and (bool(r['claimholder']), bool(r['executive'])) == applicant_class]
        if not rows:
            return None
        consumption = F(sum(r['consumption'] for r in rows), len(rows))
        accumulation = F(sum(r['stock_change'] for r in rows), len(rows))
        return dict(score=consumption + F(1, 4)*accumulation,
                    consumption=consumption, accumulation=accumulation,
                    person_ticks=len(rows), observed_ticks=len({r['tick'] for r in rows}),
                    available_window=self.tick-start+1)

    def _movement_fee(self):
        """Explicit prospective friction; zero is an allowed best-case parameter."""
        fee = getattr(self.mechanism_config, 'movement_fee_per_adult', 1)
        if type(fee) is not int or fee < 0:
            raise ValueError('movement_fee_per_adult must be a nonnegative integer')
        return fee

    def _migration_payment(self, household):
        """Quote real above-meal contributions; no current-harvest borrowing."""
        adults = [pid for pid in household if self.people[pid].age >= self.config.maturity]
        cost = len(adults)*self._movement_fee()
        left = cost
        sources = []
        for pid in household:  # Guardian first, then children in fixed PID order.
            paid = min(max(0, self.people[pid].food-2), left)
            if paid:
                sources.append((pid, paid))
                left -= paid
            if not left:
                break
        if left:
            return None, 'moving_food'
        if sum(self.people[pid].food for pid in household)-cost < 2*len(household):
            return None, 'arrival_household_liquidity'
        return tuple(sources), None

    def admission_quote(self, household, destination, payment_sources=None):
        """Pure conditional next-tick physical and bank-liquidity check.

        Current arrival holdings and opening bills must already be funded. Only
        subsequent meal/birth needs are compared with a *conditional* cooperative
        one-tick harvest projection. No projected food is credited or consumed.
        Private savings cover their owner's own meals, never an assumed tax pool.
        Material/energy quote uses the actual old snapshot and public equipment.
        """
        horizon = getattr(self.mechanism_config, 'admission_horizon', 1)
        if horizon != 1:
            return dict(accepted=False, reason='unsupported_admission_horizon', horizon=horizon)
        if type(destination) is not int or not 0 <= destination < len(self.groups):
            return dict(accepted=False, reason='invalid_destination')
        if not isinstance(household, (tuple, list)) or not household or any(
                type(pid) is not int or pid not in self.people or not self.people[pid].alive
                for pid in household) or len(set(household)) != len(household):
            return dict(accepted=False, reason='invalid_household')
        if payment_sources is None:
            payment_sources, reason = self._migration_payment(household)
            if reason:
                return dict(accepted=False, reason=reason)
        claimed = defaultdict(int)
        if not isinstance(payment_sources, (tuple, list)):
            return dict(accepted=False, reason='invalid_payment_quote')
        for source in payment_sources:
            if (not isinstance(source, (tuple, list)) or len(source) != 2
                    or type(source[0]) is not int or source[0] not in household
                    or type(source[1]) is not int or source[1] < 0):
                return dict(accepted=False, reason='invalid_payment_quote')
            claimed[source[0]] += source[1]
        cost = sum(self.people[pid].age >= self.config.maturity for pid in household)*self._movement_fee()
        if sum(claimed.values()) != cost or any(
                amount > max(0, self.people[pid].food-2) for pid,amount in claimed.items()):
            return dict(accepted=False, reason='invalid_payment_quote')
        incoming = [self.people[pid] for pid in household]
        residents = self.living(group=destination)
        if len(residents)+len(incoming) > self.config.group_capacity:
            return dict(accepted=False, reason='capacity', occupied=len(residents), incoming=len(incoming))
        paid = defaultdict(int)
        for pid, amount in payment_sources:
            paid[pid] += amount
        arrival_food = sum(p.food-paid[p.pid] for p in incoming)
        if arrival_food < 2*len(incoming):
            return dict(accepted=False, reason='arrival_household_liquidity',
                        available=arrival_food, required=2*len(incoming))
        all_people = residents + incoming
        tech = self.technology
        state = deepcopy(self.resource_states[destination])
        if state.tick_open:
            return dict(accepted=False, reason='resource_phase_open')
        next_tick = self.tick + 1
        if state.tick >= next_tick:
            return dict(accepted=False, reason='resource_clock')
        if any(e.owner is not None for e in state.equipment):
            return dict(accepted=False, reason='equipment_access_not_public')
        begin_tick(state, tech, next_tick)
        eligible = {p.pid: p for p in all_people
                    if p.alive and p.age >= self.config.maturity and p.hunger < 2
                    and p.pid not in self._displaced and p.pid not in self._harvest_excluded}
        # Match the common physical planner's costed actual-parent care schedule.
        care = defaultdict(list)
        uncovered = []
        for child in sorted((p for p in all_people if p.age < self.config.maturity),
                            key=lambda p: p.pid):
            parents = [pid for pid in child.parents if pid in eligible]
            if not parents:
                uncovered.append(child.pid)
                continue
            guardian = min(parents, key=lambda pid: (len(care.get(pid, ())), pid))
            care[guardian].append(child.pid)
        available = sorted((p for p in eligible.values() if p.pid not in care),
                           key=lambda p: (-p.age, p.pid))
        gov_shifts = 1
        gov_food = 2
        if len(available) < gov_shifts:
            return dict(accepted=False, reason='governance_labor', eligible=len(eligible),
                        care_workers=len(care), uncovered_children=uncovered)
        governors = available[:gov_shifts]
        available = available[gov_shifts:]
        orders = []
        due = sorted((e for e in state.equipment if e.expires <= next_tick),
                     key=lambda e: (e.expires, e.id))
        if due:
            orders.append(ResourceOrder('retire', equipment_id=due[0].id))
        future_count = sum(e.expires > next_tick for e in state.equipment)
        if future_count < 4:
            # An actual one-unit replacement; no free or same-phase new material.
            orders += [ResourceOrder('recycle'), ResourceOrder('build')]
        costs = {name: sum((o.quantity*getattr(tech.recipes[o.operation], name)
                           for o in orders), F(0)) for name in ('energy','labor','food')}
        shifts = _ceil(costs['labor'])
        if len(available) < shifts:
            return dict(accepted=False, reason='industrial_labor', required=shifts,
                        available=len(available), care_workers=len(care))
        industrial = available[:shifts]
        harvesters = available[shifts:]
        # Optional enforcement comes AFTER baseline industry/overhead funding,
        # just like the real controller. A mere unfunded request adds no bill.
        si = self.groups[destination]['society']
        bank = self.societies[si]['bank']
        restricted = (getattr(self.mechanism_config, 'owner_exit_restriction_enabled', False)
                      and self.mechanism_actions[destination].get('restrict_exit', False)
                      and bank >= costs['food'] + gov_food + 1 and bool(harvesters))
        if restricted:
            governors = governors + harvesters[:1]
            harvesters = harvesters[1:]
            gov_shifts += 1
            gov_food += 1
        if not harvesters:
            return dict(accepted=False, reason='no_harvest_workers')
        serviceable = sorted((e for e in state.equipment if e.built < next_tick <= e.expires),
                             key=lambda e: (e.expires, e.id))
        tokens = min(len(serviceable)*tech.service_per_equipment,
                     int(tech.recipes['operate'].capacity),
                     len(harvesters)*self.config.capital_limit)
        energy_left = state.available_energy-costs['energy']
        if energy_left < 0:
            return dict(accepted=False, reason='replacement_energy')
        if tech.recipes['operate'].energy:
            tokens = min(tokens, int(energy_left//tech.recipes['operate'].energy))
        remain = tokens
        for equipment in serviceable:
            quantity = min(tech.service_per_equipment, remain)
            if quantity:
                orders.append(ResourceOrder('operate', quantity, equipment_id=equipment.id))
                remain -= quantity
        # This fixture retains zero separate operating labor/food; reject an
        # incompatible technology instead of understating the worker/bank quote.
        if tech.recipes['operate'].labor or tech.recipes['operate'].food:
            return dict(accepted=False, reason='unsupported_operation_recipe')
        if costs['food'].denominator != 1:
            return dict(accepted=False, reason='fractional_opening_food')
        process_food = int(costs['food'])
        quote = quote_plan(state, ResourcePlan(tuple(orders)), tech,
                           available_labor=shifts, funded_food=process_food)
        if not quote.accepted:
            return dict(accepted=False, reason='industry:'+quote.reason)
        future_machines = sum(e.expires > next_tick for e in quote.resulting_state.equipment)
        if future_machines < 4:
            return dict(accepted=False, reason='replacement_capacity', future_machines=future_machines)
        si = self.groups[destination]['society']
        bank = self.societies[si]['bank']
        opening_food = process_food+gov_food
        if bank < opening_food:
            return dict(accepted=False, reason='opening_liquidity', bank=bank,
                        opening_food=opening_food, projected_food_not_usable_now=True)
        # Conditional continued cooperative work is disclosed, never presented as
        # money in the present bank or as a guaranteed realized future action.
        if any(not p.last_cooperated for p in harvesters):
            return dict(accepted=False, reason='cooperation_not_observed')
        biomass = self.groups[destination]['biomass']
        group = self.groups[destination]
        growth = min(group['growth'], group['capacity']-biomass,
                     int(biomass*F(str(self.config.renewable_regrowth_fraction))))
        reserve = int(group['capacity']*F(str(self.config.harvest_reserve_fraction)))
        requests = 4*len(harvesters)+sum(quote.service.values())
        gross = min(requests, max(0, biomass+growth-reserve))
        # Charging every projected worker one effort unit is conservative if
        # biomass limits some workers to zero; it never overstates net bank food.
        net = max(0, gross-len(harvesters))
        meal_shortfall = sum(max(0, 2-(p.food-paid[p.pid])) for p in all_people)
        # Meals precede age deaths and births. Known age expiries therefore add
        # possible birth bills, but do NOT remove a meal/work obligation or add
        # any speculative dead-person estate income to this admission budget.
        local_age_expiries = sum(p.age+1 >= self.config.maximum_age for p in all_people)
        global_age_expiries = sum(p.age+1 >= self.config.maximum_age for p in self.living())
        local_slots = max(0, self.config.group_capacity-len(all_people)+local_age_expiries)
        ceiling = getattr(self.mechanism_config, 'global_birth_ceiling', 72)
        global_slots = (local_slots if ceiling is None else
                        max(0, ceiling-len(self.living())+global_age_expiries))
        birth_slots = min(local_slots, global_slots)
        birth_allowance = 4*birth_slots
        liquidity = getattr(self.mechanism_config, 'liquidity_reserve', 4)
        projected_bank = bank-opening_food+net-meal_shortfall-birth_allowance
        result = dict(accepted=projected_bank >= liquidity,
            reason='accepted' if projected_bank >= liquidity else 'projected_food_shortfall',
            horizon=1, condition='continued observed cooperation; age expiry reserves births only, no meal/work/estate or maturation credit',
            arrival_food=arrival_food, arrival_required=2*len(incoming),
            movement_fee_per_adult=self._movement_fee(), movement_food=cost,
            opening_bank=bank, opening_food=opening_food, process_food=process_food,
            governance_food=gov_food, energy=quote.energy, material_total=state.initial_mass,
            care_workers=sorted(care), uncovered_children=uncovered,
            governance_workers=[p.pid for p in governors], industry_workers=[p.pid for p in industrial],
            harvest_workers=[p.pid for p in harvesters], paid_service=sum(quote.service.values()),
            gross_harvest=gross, net_harvest=net, meal_shortfall=meal_shortfall,
            local_age_expiries=local_age_expiries, global_age_expiries=global_age_expiries,
            birth_slots=birth_slots, birth_allowance=birth_allowance,
            projected_closing_bank=projected_bank, required_closing_liquidity=liquidity,
            future_machines=future_machines)
        return exact_json(result)

    def apply_migration(self, household, destination, require_advantage=True):
        """Apply one explicit household request, atomically after all checks.

        `require_advantage=False` is a neutral mechanism/unit-control action, not
        a bypass of transport costs, capacity, actual liquidity or admission.
        """
        ids = tuple(household) if isinstance(household, (tuple, list)) else ()
        origin = (self.people[ids[0]].group if ids and type(ids[0]) is int
                  and ids[0] in self.people else None)
        base = dict(household=list(ids), origin=origin, destination=destination)
        def rejected(reason, **extra):
            result = dict(accepted=False, reason=reason, **base, **extra)
            self._mevent('migration_rejected', **result)
            return result
        if not getattr(self.mechanism_config, 'exit_enabled', False):
            return rejected('exit_prohibited')
        if not ids or any(type(pid) is not int or pid not in self.people for pid in ids) or len(ids)!=len(set(ids)):
            return rejected('invalid_household')
        if any(not self.people[pid].alive for pid in ids):
            return rejected('dead_household_member')
        snapshot = (self._migration_household_snapshot
            if getattr(self, '_migration_snapshot_tick', None) == self.tick else None)
        allowed = snapshot.get(origin, ()) if snapshot is not None else self.households(origin)
        if origin is None or ids not in allowed or any(self.people[pid].group != origin for pid in ids):
            return rejected('household_membership')
        if getattr(self, 'exit_barrier_active', lambda group: False)(origin):
            return rejected('funded_origin_exit_barrier')
        if type(destination) is not int or not 0 <= destination < len(self.groups) or destination==origin:
            return rejected('invalid_destination')
        moved = getattr(self, '_migration_moved', set()) if getattr(self, '_migration_tick', None)==self.tick else set()
        if set(ids)&moved:
            return rejected('already_moved_this_tick')
        if hasattr(self, 'governance_funded') and (not self.governance_funded(origin) or not self.governance_funded(destination)):
            return rejected('governance_unfunded')
        payment, reason = self._migration_payment(ids)
        if reason:
            return rejected(reason)
        cost = sum(amount for _, amount in payment)
        scores = None
        if require_advantage:
            comparisons = []
            advantage = F(0)
            for pid in ids:
                category = self._migration_class(pid)
                source_score = self.migration_score(origin, category)
                target_score = self.migration_score(destination, category)
                if source_score is None or target_score is None:
                    return rejected('no_comparable_observations', unmatched_pid=pid,
                                    applicant_class=list(category))
                advantage += target_score['score']-source_score['score']
                comparisons.append(dict(pid=pid, applicant_class=list(category),
                                        origin=source_score, destination=target_score))
            benefit = 12*advantage
            threshold = F(1,4)*cost
            scores = exact_json(dict(members=comparisons, benefit=benefit,
                                     moving_threshold=threshold,
                                     rule='12*sum(member matched-class score advantages)'))
            if benefit <= threshold:
                return rejected('no_strict_advantage', scores=scores)
        admission = self.admission_quote(ids, destination, payment)
        if not admission['accepted']:
            return rejected('admission:'+admission['reason'], admission=admission, scores=scores)
        # No action before this point mutates resources, people, observations or RNG.
        old_society = self.groups[origin]['society']
        new_society = self.groups[destination]['society']
        carried_before = {pid:self.people[pid].food for pid in ids}
        for pid, amount in payment:
            self.people[pid].food -= amount
            self.outflows['migration'] += amount
            self._pflow(pid, 'migration_cost', debit=amount, origin=origin, destination=destination)
        for pid in ids:
            self.people[pid].group=destination
            self.people[pid].society=new_society
            self.societies[old_society]['migration_out'] += 1
            self.societies[new_society]['migration_in'] += 1
        self._migration_tick=self.tick
        self._migration_moved=set(moved)|set(ids)
        result=dict(accepted=True,reason='accepted',**base,food_cost=cost,
            movement_fee_per_adult=self._movement_fee(),
            payment_sources=list(payment),portable_food_before=carried_before,
            portable_food_after={pid:self.people[pid].food for pid in ids},
            public_resources_moved=0,admission=admission,scores=scores)
        self._mevent('migration_committed',**result)
        return result

    def _order_migration_queue(self, households):
        """Return the default rotation of the frozen household roster."""
        if households:
            offset=self.tick%len(households)
            households=households[offset:]+households[:offset]
        return households

    def _migration_phase(self):
        """Fixed rotating applications over a single frozen observation snapshot."""
        if not getattr(self.mechanism_config, 'exit_enabled', False):
            self._mevent('migration_closed', reason='exit_prohibited')
            return []
        if getattr(self, '_migration_snapshot_tick', None) != self.tick:
            self._migration_snapshot_tick=self.tick
            self._migration_observation_snapshot=deepcopy(getattr(self,'observations',()))
            self._migration_household_snapshot={site:tuple(self.households(site))
                                               for site in range(len(self.groups))}
        if getattr(self, '_migration_tick', None) != self.tick:
            self._migration_tick=self.tick
            self._migration_moved=set()
        households=[h for site in range(len(self.groups))
                    for h in self._migration_household_snapshot[site]]
        households=self._order_migration_queue(households)
        results=[]
        for household in households:
            if set(household)&self._migration_moved:
                continue
            origin=self.people[household[0]].group
            categories=[self._migration_class(pid) for pid in household]
            own=[self.migration_score(origin,category) for category in categories]
            if any(score is None for score in own):
                self._mevent('migration_no_application',household=list(household),origin=origin,
                             reason='no_comparable_origin_observations')
                continue
            candidates=[]
            for destination in range(len(self.groups)):
                if destination==origin:
                    continue
                scores=[self.migration_score(destination,category) for category in categories]
                if all(score is not None for score in scores):
                    candidates.append((destination,sum(score['score'] for score in scores)))
            candidates.sort(key=lambda row:(-row[1],(row[0]-self.tick)%len(self.groups)))
            if not candidates:
                self._mevent('migration_no_application',household=list(household),origin=origin,
                             reason='no_comparable_destination_observations')
            for destination,_ in candidates:
                result=self.apply_migration(household,destination,require_advantage=True)
                results.append(result)
                if result['accepted']:
                    break
        return results
