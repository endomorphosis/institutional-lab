"""Bounded, auditable strategic societies; an additive v0.6 research layer.

No optimizer, empirical human types, or equilibrium claim. The inherited v0.5
engine is untouched, and disabling this layer reproduces its physical trajectory.
"""
from dataclasses import asdict, dataclass
import math
from random import Random

from .conflict import ConflictConfig, ConflictWorld
from .multilevel import REGIMES


@dataclass(frozen=True)
class StrategicConfig(ConflictConfig):
    strategic_enabled: bool = True
    institutional_authorization: bool = True
    opportunity_cost_weight: float = 1.
    intelligence_noise: float = .2
    uncertainty_aversion: float = .25
    policy_learning: bool = True
    policy_learning_rate: float = .2
    policy_cultural_learning: float = .05
    security_horizon: int = 3
    treaty_mode: str = 'escrow'
    treaty_duration: int = 4
    treaty_bond: int = 4
    treaty_negotiation_cost: int = 1
    escrow_opportunity_cost: float = .15
    ideology_preferences_enabled: bool = True
    ideology_raid_values: tuple = (0., -1., 0., 1.)
    ideology_solidarity: tuple = (0., .25, .75, .25)
    ideology_promise_costs: tuple = (0., 1., .5, .25)
    credit_enabled: bool = True
    credit_amount: int = 2
    credit_duration: int = 3
    credit_reserve: int = 4

    def __post_init__(self):
        super().__post_init__()
        for name in ('strategic_enabled', 'institutional_authorization', 'policy_learning',
                     'ideology_preferences_enabled', 'credit_enabled'):
            if type(getattr(self, name)) is not bool:
                raise ValueError(name + ' must be bool')
        if self.treaty_mode not in ('none', 'cheap_talk', 'escrow'):
            raise ValueError('unknown treaty_mode')
        for name in ('security_horizon', 'treaty_duration', 'credit_duration'):
            if type(getattr(self, name)) is not int or getattr(self, name) < 1:
                raise ValueError(name + ' must be a positive integer')
        for name in ('treaty_bond', 'treaty_negotiation_cost', 'credit_amount', 'credit_reserve'):
            if type(getattr(self, name)) is not int or getattr(self, name) < 0:
                raise ValueError(name + ' must be a nonnegative integer')
        for name in ('opportunity_cost_weight', 'uncertainty_aversion', 'escrow_opportunity_cost'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(name + ' must be finite and nonnegative')
        for name in ('intelligence_noise', 'policy_learning_rate', 'policy_cultural_learning'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= 1:
                raise ValueError(name + ' must lie in [0,1]')
        for name in ('ideology_raid_values', 'ideology_solidarity', 'ideology_promise_costs'):
            values = getattr(self, name)
            if not isinstance(values, tuple) or len(values) != 4 or any(
                    isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) for x in values):
                raise ValueError(name + ' must be a four-number tuple')
            if name != 'ideology_raid_values' and any(x < 0 for x in values):
                raise ValueError(name + ' cannot contain negative preferences')


STRATEGIC_METRICS = (
    'raid_proposals', 'raid_authorized', 'raid_rejected', 'volunteer_rejections',
    'work_choices', 'forecast_work_cost', 'forecast_uncertainty_cost',
    'defense_proposals', 'defense_authorized', 'treaty_proposals',
    'treaties_signed', 'treaty_breaches', 'treaty_expirations',
    'treaty_escrow_posted', 'treaty_escrow_returned', 'treaty_escrow_forfeited',
    'policy_updates', 'policy_copies', 'credit_issued', 'credit_food',
    'credit_repaid', 'credit_defaulted',
)


class StrategicWorld(ConflictWorld):
    def __init__(self, seed=0, config=StrategicConfig(), regimes=REGIMES, initial_override=None):
        if not isinstance(config, StrategicConfig):
            raise ValueError('StrategicWorld requires StrategicConfig')
        # inventory/check are virtual during ancestor initialization.
        self.treaties, self.credits = [], []
        super().__init__(seed, config, regimes, initial_override)
        self.strategic_rng = Random((seed << 32) + 0x57A7E61C)
        self.strategic_metrics = dict.fromkeys(STRATEGIC_METRICS, 0)
        self.strategic_events = []
        self.conflict_policy = [dict(group=i, successes=0., failures=0., observations=0,
                                     threat=.25, raid_return_bias=0.) for i in range(len(self.groups))]
        self._credit_exclusion = {}
        if self.strategic_active:
            self.outflows['diplomacy'] = 0
        self.check()

    @property
    def strategic_active(self):
        return self.config.strategic_enabled and self.config.conflict_enabled

    def inventory(self):
        return super().inventory() + sum(sum(t['escrow'].values()) for t in self.treaties)

    def _strategic_event(self, event, **values):
        if self.strategic_active:
            self.strategic_events.append(dict(tick=self._phase_tick, event=event, **values))

    def preferences(self, pid):
        """Declared doctrine utilities; unrelated to ancestry, genes or competence."""
        if not self.config.ideology_preferences_enabled:
            return dict(raid=0., solidarity=0., promise=0.)
        ideology = self.identities[pid].ideology
        c = self.config
        return dict(raid=c.ideology_raid_values[ideology],
                    solidarity=c.ideology_solidarity[ideology],
                    promise=c.ideology_promise_costs[ideology])

    def electorate(self, society):
        s = self.societies[society]
        self._choose_controller(society)
        if s['regime'] == 'neo_monarchy':
            return [(p, s['holdings'].get(p.pid, 0)) for p in self.living(adult=True)
                    if s['holdings'].get(p.pid, 0) > 0]
        if s['regime'] == 'hereditary':
            ruler = self.people.get(s['controller'])
            return [(ruler, 1)] if ruler and ruler.alive and ruler.society == society and ruler.age >= self.config.maturity else []
        return [(p, 1) for p in self.living(society=society, adult=True)]

    def decision(self, society, kind, scores, **payload):
        """Strict weighted-majority consent, with an auditable score per voter.

        `scores` are proposed utilities, not votes assigned by regime labels.
        Nonvoters can be taxed. Soldier participation is checked separately.
        """
        electorate = self.electorate(society)
        ballots = [dict(pid=p.pid, weight=weight, utility=scores.get(p.pid, 0.),
                        approve=scores.get(p.pid, 0.) > 0) for p, weight in electorate]
        total = sum(x['weight'] for x in ballots)
        yes = sum(x['weight'] for x in ballots if x['approve'])
        approved = bool(total and yes * 2 > total)
        if not self.config.institutional_authorization:
            approved = bool(self.living(society=society, adult=True))
        self._strategic_event('decision', society=society, kind=kind,
            regime=self.societies[society]['regime'], authorized=approved,
            authorization_bypassed=not self.config.institutional_authorization,
            yes_weight=yes, total_weight=total, ballots=ballots, **payload)
        return approved

    def _funding_plan(self, society, amount):
        """Treasury first, then a rotating equal-unit resident levy above meals."""
        if type(amount) is not int or amount < 0:
            raise ValueError('funding amount must be a nonnegative integer')
        bank = min(amount, self.societies[society]['bank'])
        rest = amount - bank
        residents = sorted(self.living(society=society, adult=True), key=lambda p: p.pid)
        if residents:
            offset = self._phase_tick % len(residents)
            residents = residents[offset:] + residents[:offset]
        private = {p.pid: 0 for p in residents}
        while rest:
            eligible = [p for p in residents if p.food - private[p.pid] > 2]
            if not eligible:
                return None
            for p in eligible:
                private[p.pid] += 1
                rest -= 1
                if not rest:
                    break
        return dict(society=society, bank=bank, private={p: x for p, x in private.items() if x}, amount=amount)

    def _execute_funding(self, plan, bucket=None):
        """Commit a preflighted plan; with no bucket the caller must escrow it."""
        si = plan['society']
        if self.societies[si]['bank'] < plan['bank'] or any(
                self.people[pid].food < amount + 2 for pid, amount in plan['private'].items()):
            raise RuntimeError('stale funding plan')
        self.societies[si]['bank'] -= plan['bank']
        for pid, amount in plan['private'].items():
            self.people[pid].food -= amount
        if bucket is not None:
            self.outflows[bucket] += plan['amount']
        self._strategic_event('funding', purpose=bucket or 'escrow', **plan)

    def _burden(self, person, plan):
        residents = self.living(society=plan['society'])
        # A declared equal-resident shadow value for public stores; shares are
        # voting rights here, not an invented redeemable food asset.
        bank_claim = plan['bank'] / max(1, len(residents)) if person.society == plan['society'] else 0.
        return plan['private'].get(person.pid, 0) + bank_claim

    def expected_work_components(self, person):
        """Forecast net private/public harvest using observable behavior.

        Expected demand proportions ration the next renewable biomass. Public
        output is a society asset, NOT the cooperative worker's personal wage.
        The ballot uses an explicit equal-resident expected public claim, not
        foresight about the inherited allocator's eventual chosen policy.
        """
        if person.hunger >= 2 or person.pid in self._displaced:
            return dict(private=0., public=0.)
        c, g = self.config, self.groups[person.group]
        members = self.living(group=person.group)
        adults = [p for p in members if p.age >= c.maturity and p.hunger < 2 and p.pid not in self._displaced]
        def cooperation(p):
            cultural = (1. if p.culture == 'C' else 0. if p.culture == 'D' else
                        float(sum(q.tag == p.tag for q in members) * 2 >= len(members)) if p.culture == 'E' else
                        float(g['cooperation_history'] >= .5))
            # Hidden inherited alleles are never read by the decision policy.
            probability = c.genetic_strength * .5 + (1 - c.genetic_strength) * cultural
            observed = self._recent_contribution.get(p.pid)
            return .5 * probability + .5 * int(observed) if observed is not None else probability
        probabilities = {p.pid: cooperation(p) for p in adults}
        demand = sum((4 * probabilities[p.pid] + c.defection_temptation * (1 - probabilities[p.pid]))
                     * c.harvest_participation_by_society[p.society] for p in adults)
        supply = min(g['capacity'], g['biomass'] + g['growth'])
        ration = min(1., supply / demand) if demand else 0.
        probability = probabilities.get(person.pid, 0.)
        participation = c.harvest_participation_by_society[person.society]
        return dict(private=(1 - probability) * max(0., c.defection_temptation * ration - 1) * participation,
                    public=probability * max(0., 4 * ration - 1) * participation)

    def expected_work(self, person):
        """Total net physical production, separated from a personal wage."""
        return sum(self.expected_work_components(person).values())

    def active_treaty(self, first, second):
        pair = tuple(sorted((first, second)))
        return next((t for t in self.treaties if t['status'] == 'active' and tuple(t['societies']) == pair
                     and self._phase_tick < t['expires']), None)

    def forecast_raid(self, party, target, observe=False):
        """Price work, uncertain outcome, casualty exposure and a known bond.

        `observe=False` is deterministic. Actual resolution always uses physical
        odds, never the agent's noisy or learned prediction.
        """
        if not party:
            raise ValueError('raid party must not be empty')
        c = self.config
        _, actual, actual_loot = super().raid_expected_net(party, target)
        source, society = party[0].group, party[0].society
        policy = self.conflict_policy[source]
        noise = self.strategic_rng.uniform(-c.intelligence_noise, c.intelligence_noise) if observe else 0.
        signal = max(0., min(1., actual + noise))
        observations = policy['successes'] + policy['failures'] if c.policy_learning else 0.
        learned = (policy['successes'] + 1) / (observations + 2)
        estimated = (2 * signal + observations * learned) / (2 + observations)
        loot_noise = self.strategic_rng.uniform(-c.intelligence_noise, c.intelligence_noise) if observe else 0.
        loot = max(0., min(c.raid_loot_cap, actual_loot * (1 + loot_noise)))
        work = {p.pid: self.expected_work_components(p) for p in party}
        private_work = {pid: c.opportunity_cost_weight * value['private'] for pid, value in work.items()}
        public_work = c.opportunity_cost_weight * sum(value['public'] for value in work.values())
        work_cost = sum(private_work.values()) + public_work
        risk = c.casualty_probability * (1 - .75 * estimated) * len(party) * c.casualty_aversion
        uncertainty = c.uncertainty_aversion * loot * math.sqrt(estimated * (1 - estimated) / (observations + 2))
        treaty = self.active_treaty(society, self.groups[target]['society'])
        breach = treaty['escrow'].get(society, 0) if treaty else 0
        bias = policy['raid_return_bias'] if c.policy_learning else 0.
        material = estimated * loot - c.raid_cost - risk - work_cost - breach
        return dict(source=source, target=target, actual_probability=actual,
                    estimated_probability=estimated, loot=loot, actual_loot_cap=actual_loot,
                    work_cost=work_cost, private_work_costs=private_work, public_work_cost=public_work,
                    casualty_cost=risk, uncertainty_cost=uncertainty,
                    breach_cost=breach, expected_material_net=material,
                    decision_net=material - uncertainty + bias,
                    learned_return_bias=bias, treaty_id=treaty['id'] if treaty else None)

    def raid_expected_net(self, party, target_group):
        if not self.strategic_active or not hasattr(self, 'conflict_policy'):
            return super().raid_expected_net(party, target_group)
        f = self.forecast_raid(party, target_group)
        return f['decision_net'], f['actual_probability'], f['actual_loot_cap']

    def _party_costs(self, party):
        rest, costs = self.config.raid_cost, {}
        for p in party:
            costs[p.pid] = min(rest, max(0, p.food - 2))
            rest -= costs[p.pid]
        return None if rest else costs

    def raid_utilities(self, party, forecast):
        """Explicit beneficiaries, fees, community interests and doctrine values."""
        c, si = self.config, party[0].society
        costs = self._party_costs(party)
        if costs is None:
            return {}
        residents = self.living(society=si)
        party_ids = {p.pid for p in party}
        scores = {}
        for p in self.living(adult=True):
            pref = self.preferences(p.pid)
            resident = p.society == si
            community = pref['solidarity'] * forecast['decision_net'] / max(1, len(residents))
            own = 0.
            if p.pid in party_ids:
                own = (forecast['estimated_probability'] * forecast['loot'] / len(party) - costs[p.pid]
                       - forecast['private_work_costs'][p.pid]
                       - (forecast['casualty_cost'] + forecast['uncertainty_cost'] - forecast['learned_return_bias']) / len(party))
            if resident:
                own -= (forecast['breach_cost'] + forecast['public_work_cost']) / max(1, len(residents))
            # Nonresident owners can care through their declared solidarity but
            # get no fictitious private loot/dividend from soldiers' food.
            score = own + community + pref['raid']
            if forecast['treaty_id'] is not None:
                score -= pref['promise']
            scores[p.pid] = score
        return scores

    def _prepare_defense(self):
        if not self.strategic_active:
            return super()._prepare_defense()
        c = self.config
        self._transfer_estates()
        self._settle_treaties()
        if c.credit_enabled:
            self._credit_phase()
        if c.treaty_mode != 'none':
            self._negotiate_treaties()
        self._personal_defense = {}
        self._group_defense = dict.fromkeys(range(len(self.groups)), 0)
        for si in range(len(self.societies)):
            adults = [p for p in self.living(society=si, adult=True) if p.hunger < 2]
            amount = c.defense_investment * len(adults)
            plan = self._funding_plan(si, amount)
            if not amount or plan is None:
                continue
            self.strategic_metrics['defense_proposals'] += 1
            benefits = {}
            for gi, group in enumerate(self.groups):
                if group['society'] != si:
                    continue
                defenders = sum(p.group == gi for p in adults)
                attack = c.raid_party_size
                old = attack / (attack + min(defenders, attack))
                new = attack / (attack + min(defenders, attack) + c.defense_effectiveness * c.defense_investment * defenders)
                threat = self.conflict_policy[gi]['threat']
                casualty_harm = .75 * c.casualty_probability * min(defenders, attack) * c.casualty_aversion
                # Paid guards expire this tick: do not multiply their service
                # by the separate multi-tick treaty valuation horizon.
                benefits[gi] = threat * (old - new) * (c.raid_loot_cap + casualty_harm)
            scores = {}
            for person in self.living(adult=True):
                own = benefits.get(person.group, 0) / max(1, len(self.living(group=person.group))) if person.society == si else 0.
                social = self.preferences(person.pid)['solidarity'] * sum(benefits.values()) / max(1, len(self.living(society=si)))
                scores[person.pid] = own + social - self._burden(person, plan)
            if not self.decision(si, 'defense', scores, funding=plan, expected_protection=benefits):
                continue
            self.strategic_metrics['defense_authorized'] += 1
            self._execute_funding(plan, 'conflict_defense')
            for person in adults:
                self._personal_defense[person.pid] = c.defense_investment
                self._group_defense[person.group] += c.defense_investment
                self.group_conflict[person.group]['defense_costs'] += c.defense_investment
            self.conflict_metrics['defense_spending'] += amount

    def _raids(self):
        if not self.strategic_active:
            return super()._raids()
        c, rng = self.config, self.strategic_rng
        groups = list(range(len(self.groups)))
        rng.shuffle(groups)
        for source in groups:
            si = self.groups[source]['society']
            capable = [p for p in self.living(group=source, adult=True) if p.hunger < 2 and p.pid not in self._displaced]
            if not capable:
                continue
            self.conflict_metrics['raid_opportunities'] += 1
            # Lower foregone-output workers are considered first. Food/pid break
            # ties, not ancestry/ideology or innate military competence.
            party = sorted(capable, key=lambda p: (self.expected_work(p), -p.food, p.pid))[:c.raid_party_size]
            if self._party_costs(party) is None:
                self.conflict_metrics['raid_unaffordable'] += 1
                continue
            candidates = []
            for target, group in enumerate(self.groups):
                if group['society'] == si or not self.living(group=target):
                    continue
                forecast = self.forecast_raid(party, target, observe=True)
                scores = self.raid_utilities(party, forecast)
                candidates.append((sum(scores[p.pid] for p in party), target, forecast, scores))
            if not candidates:
                continue
            _, target, forecast, scores = max(candidates, key=lambda x: (x[0], -x[1]))
            self.strategic_metrics['forecast_work_cost'] += forecast['work_cost']
            self.strategic_metrics['forecast_uncertainty_cost'] += forecast['uncertainty_cost']
            self.strategic_metrics['raid_proposals'] += 1
            self._strategic_event('raid_forecast', party=[p.pid for p in party], utilities=scores, **forecast)
            # A lawful authorization does not erase soldiers' private incentives.
            authorized = self.decision(si, 'raid', scores, source=source, target=target, forecast=forecast)
            willing = all(scores[p.pid] > 0 for p in party)
            if not willing:
                self.strategic_metrics['volunteer_rejections'] += 1
            if not authorized or not willing:
                self.strategic_metrics['raid_rejected'] += 1
                self.strategic_metrics['work_choices'] += 1
                self.conflict_metrics['raid_peace_choices'] += 1
                self._strategic_event('work_choice', source=source, target=target,
                                      authorized=authorized, volunteers=willing)
                continue
            self.strategic_metrics['raid_authorized'] += 1
            self._execute_strategic_raid(source, target, party, forecast)

    def _execute_strategic_raid(self, source, target, party, forecast):
        index = len(self.conflict_events)
        if not super()._raid(source, target, party, forecast['decision_net'], forecast['actual_probability']):
            return False
        raid = next(x for x in self.conflict_events[index:] if x['event'] == 'raid')
        if forecast['treaty_id'] is not None:
            self._breach_treaty(forecast['treaty_id'], self.groups[source]['society'])
        if self.config.policy_learning:
            policy = self.conflict_policy[source]
            policy['successes' if raid['success'] else 'failures'] += 1
            policy['observations'] += 1
            # Error concerns raid loot only, not the unobserved work counterfactual.
            error = raid['food'] - forecast['estimated_probability'] * forecast['loot']
            rate = self.config.policy_learning_rate
            policy['raid_return_bias'] = max(-self.config.raid_loot_cap, min(self.config.raid_loot_cap,
                (1 - rate) * policy['raid_return_bias'] + rate * error))
            self.strategic_metrics['policy_updates'] += 1
            self._strategic_event('policy_experience', group=source, success=raid['success'],
                                  prediction_error=error, state=dict(policy))
        return True

    def _treaty_scores(self, si, other, funding, bond):
        residents = self.living(society=si)
        n = max(1, len(residents))
        local_groups = [i for i, g in enumerate(self.groups) if g['society'] == si]
        threat = sum(self.conflict_policy[i]['threat'] for i in local_groups) / max(1, len(local_groups))
        # Protection is a fallible expectation, not enforced peace. A zero-bond
        # promise has only the peers' publicly stated promise aversion as backing.
        peers = self.living(society=other, adult=True)
        promise = sum(self.preferences(p.pid)['promise'] for p in peers) / max(1, len(peers))
        credibility = min(.95, .15 + .15 * promise + bond / max(1, bond + self.config.raid_loot_cap))
        protection = min(self.config.security_horizon, self.config.treaty_duration) * threat * credibility * self.config.raid_loot_cap
        scores = {}
        for p in self.living(adult=True):
            pref = self.preferences(p.pid)
            benefit = protection / n if p.society == si else 0.
            # Aggressive doctrine values explicitly price the foregone option.
            option = max(0., pref['raid']) * min(self.config.security_horizon, self.config.treaty_duration)
            burden = self._burden(p, funding)
            # Deposits remain food assets but are unavailable for meals/defense.
            locked_share = bond / n if p.society == si else 0.
            scores[p.pid] = benefit * (1 + pref['solidarity']) - option - burden + locked_share * (1 - self.config.escrow_opportunity_cost)
        return scores

    def _negotiate_treaties(self):
        c = self.config
        pairs = [(i, j) for i in range(3) for j in range(i + 1, 3)]
        self.strategic_rng.shuffle(pairs)
        for first, second in pairs:
            if self.active_treaty(first, second) or not all(self.living(society=s, adult=True) for s in (first, second)):
                continue
            bond = c.treaty_bond if c.treaty_mode == 'escrow' else 0
            plans = {si: self._funding_plan(si, bond + c.treaty_negotiation_cost) for si in (first, second)}
            if any(p is None for p in plans.values()):
                continue
            self.strategic_metrics['treaty_proposals'] += 1
            choices = [self.decision(si, 'treaty', self._treaty_scores(si, other, plans[si], bond),
                       counterparty=other, bond=bond, duration=c.treaty_duration, funding=plans[si])
                       for si, other in ((first, second), (second, first))]
            if not all(choices):
                continue
            treaty = dict(id=len(self.treaties), societies=[first, second], signed=self._phase_tick,
                          expires=self._phase_tick + c.treaty_duration, status='active',
                          escrow={first: bond, second: bond}, deposits={first: bond, second: bond})
            # Both full plans were authorized; no unilateral deposit is stranded.
            for si in (first, second):
                self._execute_funding(plans[si])
                self.outflows['diplomacy'] += c.treaty_negotiation_cost
            self.treaties.append(treaty)
            self.strategic_metrics['treaties_signed'] += 1
            self.strategic_metrics['treaty_escrow_posted'] += 2 * bond
            self._strategic_event('treaty_signed', treaty=dict(treaty), funding=plans)

    def _settle_treaties(self):
        for treaty in self.treaties:
            if treaty['status'] != 'active' or self._phase_tick < treaty['expires']:
                continue
            returned = sum(treaty['escrow'].values())
            for si, amount in treaty['escrow'].items():
                self.societies[si]['bank'] += amount
            treaty['escrow'] = dict.fromkeys(treaty['societies'], 0)
            treaty['status'] = 'expired'
            self.strategic_metrics['treaty_expirations'] += 1
            self.strategic_metrics['treaty_escrow_returned'] += returned
            self._strategic_event('treaty_expired', treaty=treaty['id'], returned=returned)

    def _breach_treaty(self, treaty_id, aggressor):
        treaty = self.treaties[treaty_id]
        if treaty['status'] != 'active' or aggressor not in treaty['societies'] or self._phase_tick >= treaty['expires']:
            raise ValueError('cannot breach inactive/unrelated treaty')
        victim = next(si for si in treaty['societies'] if si != aggressor)
        forfeited, returned = treaty['escrow'][aggressor], treaty['escrow'][victim]
        self.societies[victim]['bank'] += forfeited + returned
        treaty['escrow'] = dict.fromkeys(treaty['societies'], 0)
        treaty.update(status='breached', aggressor=aggressor, breached=self._phase_tick)
        self.strategic_metrics['treaty_breaches'] += 1
        self.strategic_metrics['treaty_escrow_forfeited'] += forfeited
        self.strategic_metrics['treaty_escrow_returned'] += returned
        self._strategic_event('treaty_breached', treaty=treaty_id, aggressor=aggressor,
                              victim=victim, forfeited=forfeited, returned=returned)

    def _credit_phase(self):
        """Voluntary zero-interest food loans, repayment/default, no minted food."""
        c = self.config
        for loan in self.credits:
            if loan['status'] != 'active':
                continue
            borrower, lender = self.people[loan['borrower']], self.people[loan['lender']]
            repay = min(loan['outstanding'], max(0, borrower.food - 2)) if borrower.alive else 0
            if repay:
                borrower.food -= repay
                if lender.alive:
                    lender.food += repay
                else:
                    self.societies[loan['lender_society']]['bank'] += repay
                loan['outstanding'] -= repay
                loan['repaid'] += repay
                self.strategic_metrics['credit_repaid'] += repay
                self._strategic_event('credit_repayment', credit=loan['id'], food=repay)
            if not loan['outstanding']:
                loan['status'] = 'repaid'
                self._observe(borrower.pid, True)
            elif not borrower.alive or self._phase_tick >= loan['due']:
                self.strategic_metrics['credit_defaulted'] += loan['outstanding']
                self._strategic_event('credit_default', credit=loan['id'], food=loan['outstanding'], borrower_dead=not borrower.alive)
                loan['written_off'] = loan['outstanding']
                loan['outstanding'] = 0
                loan['status'] = 'defaulted'
                self._credit_exclusion[borrower.pid] = self._phase_tick + c.credit_duration
                self._observe(borrower.pid, False)
        borrowers = [p for p in self.living(adult=True) if p.food < 2 and self._credit_exclusion.get(p.pid, 0) <= self._phase_tick
                     and not any(x['status'] == 'active' and x['borrower'] == p.pid for x in self.credits)]
        self.strategic_rng.shuffle(borrowers)
        for borrower in borrowers:
            donors = [p for p in self.living(adult=True) if p.pid != borrower.pid and p.food > c.credit_reserve]
            offers = []
            for lender in donors:
                amount = min(c.credit_amount, 2 - borrower.food, lender.food - c.credit_reserve)
                trust = self.identities[borrower.pid].reputation
                solidarity = self.preferences(lender.pid)['solidarity']
                utility = trust * amount - amount + solidarity * 4 * amount
                if amount and utility > 0:
                    offers.append((utility, lender.pid, amount))
            if not offers:
                continue
            utility, lender_id, amount = max(offers)
            lender = self.people[lender_id]
            lender.food -= amount
            borrower.food += amount
            loan = dict(id=len(self.credits), lender=lender_id, lender_society=lender.society,
                        borrower=borrower.pid, principal=amount, outstanding=amount,
                        issued=self._phase_tick, due=self._phase_tick + c.credit_duration,
                        repaid=0, written_off=0, status='active')
            self.credits.append(loan)
            self.strategic_metrics['credit_issued'] += 1
            self.strategic_metrics['credit_food'] += amount
            self._strategic_event('credit_issued', credit=dict(loan), lender_utility=utility,
                                  borrower_accepts=True, reason='current_meal_before_surplus_only_repayment')

    def _learn_policy(self):
        if not self.config.policy_learning:
            return
        rate = self.config.policy_learning_rate
        for group, policy in enumerate(self.conflict_policy):
            policy['threat'] = (1 - rate) * policy['threat'] + rate * int(group in self._tick_raided)
        previous = [dict(p) for p in self.conflict_policy]
        scores = [sum(p.nutrition for p in self.living(group=i) if p.age > 0) /
                  max(1, sum(p.age > 0 for p in self.living(group=i))) for i in range(len(self.groups))]
        for group, policy in enumerate(self.conflict_policy):
            better = [i for i, score in enumerate(scores) if score > scores[group] and self.living(group=i, adult=True)]
            if not better or not self.living(group=group, adult=True) or self.strategic_rng.random() >= self.config.policy_cultural_learning:
                continue
            model = self.strategic_rng.choice(better)
            # Partial snapshot imitation; foreign evidence is not falsely counted
            # as locally observed combat or copied as an inherited allele.
            policy['raid_return_bias'] = .5 * (policy['raid_return_bias'] + previous[model]['raid_return_bias'])
            self.strategic_metrics['policy_copies'] += 1
            self._strategic_event('policy_copy', group=group, model=model,
                                  raid_return_bias=policy['raid_return_bias'])

    def step(self):
        super().step()
        if self.strategic_active:
            self._learn_policy()
        self.check()

    def check(self):
        super().check()
        for treaty in self.treaties:
            if any(type(x) is not int or x < 0 for x in treaty['escrow'].values()):
                raise RuntimeError('invalid treaty escrow')
            if treaty['status'] != 'active' and any(treaty['escrow'].values()):
                raise RuntimeError('closed treaty retains escrow')
        if not hasattr(self, 'strategic_metrics'):
            return
        m = self.strategic_metrics
        escrow = sum(sum(t['escrow'].values()) for t in self.treaties)
        if m['treaty_escrow_posted'] != escrow + m['treaty_escrow_returned'] + m['treaty_escrow_forfeited']:
            raise RuntimeError('escrow event identity violated')
        outstanding = sum(x['outstanding'] for x in self.credits)
        if m['credit_food'] != m['credit_repaid'] + m['credit_defaulted'] + outstanding:
            raise RuntimeError('credit claim event identity violated')
        if any(type(x['outstanding']) is not int or not 0 <= x['outstanding'] <= x['principal']
               or x['principal'] != x['outstanding'] + x['repaid'] + x['written_off'] for x in self.credits):
            raise RuntimeError('invalid credit outstanding balance')
        for policy in self.conflict_policy:
            if not 0 <= policy['threat'] <= 1 or not all(math.isfinite(policy[k]) for k in ('successes', 'failures', 'raid_return_bias')):
                raise RuntimeError('invalid learned policy')

    def report(self):
        report = super().report()
        report.update(model='strategic_societies_v0.6', strategic_active=self.strategic_active,
            strategic_metrics=dict(self.strategic_metrics),
            strategic_events=list(self.strategic_events),
            treaties=[{**t, 'escrow': dict(t['escrow']), 'deposits': dict(t['deposits'])} for t in self.treaties],
            credits=[dict(x) for x in self.credits], conflict_policy=[dict(x) for x in self.conflict_policy])
        if self.strategic_active:
            report['ledger']['escrow'] = sum(sum(t['escrow'].values()) for t in self.treaties)
            report['ledger']['credit_outstanding'] = sum(x['outstanding'] for x in self.credits)
            report['legacy_v05_limits'] = list(report['limits'])
            report['limits'] = report['limits'][:5]
        report['limits'].extend([
            'v0.6 active layer overrides v0.5 fixed raid opportunity rates, private guard choice and raid forecasts; legacy claims above describe inherited v0.5 only where not overridden',
            'Every capable group considers a raid each tick; raid_probability and raid_probability_by_society are inactive in the enabled strategic layer',
            'Work opportunity splits private net harvest and public production; soldiers lose private harvest while every resident prices an equal share of forgone public output, an explicit allocation forecast that need not match the realized institutional allocator; no labor market or optimized strategy',
            'Doctrine preference vectors are arbitrary declared utilities, separate from identity affinity; changing ideology can change doctrine and identity matching simultaneously',
            'Public treasuries and treaty escrow cannot be plundered; private residents are raid victims; this asymmetry can affect institution comparisons',
            'Defense and treaty levies may coerce nonvoters; raids additionally require every selected soldier to accept; no conscription, general army budget, territorial conquest or professional military',
            'Treaty escrow is enforced by a trusted incorruptible external custodian; negotiation consumes food, deposits lock food, expiry returns it to society treasury rather than individual taxpayers',
            'Treaties cover inter-society raids only, not interpersonal theft; cheap talk retains a negotiation cost and normative promise preferences but no collateral',
            'Noisy signals are perturbed true current physical quantities, with globally pooled group success experience; intelligence acquisition and deceptive diplomacy are not modeled',
            'Food credit shifts adult consumption over time without creating food; positive lender utility and assumed borrower acceptance authorize issuance; automatic surplus-only repayment can default at incapacity/death and stains shared aid reputation (a poverty-stigma coupling, not proof of dishonesty); no collateral, interest, courts or market',
            'Public food/casualty utility, threat beliefs, ideological doctrine and learning rules are hypotheses; mechanism activation and invariant checks are not empirical calibration or equilibrium evidence',
        ])
        return report


def run(seed=0, config=StrategicConfig(), regimes=REGIMES, initial_override=None):
    world = StrategicWorld(seed, config, regimes, initial_override)
    for _ in range(config.horizon):
        world.step()
    return world.report()
