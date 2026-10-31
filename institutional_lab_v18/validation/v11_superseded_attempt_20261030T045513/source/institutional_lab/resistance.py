"""Cultural political resistance with conserved resources and marginal incentives.

This bounded extension adds no genetic anti-domination trait. Social labels can
mediate discrimination, never inherited political competence or moral worth.
"""
from dataclasses import dataclass
import hashlib
import json
import math
from random import Random

from .coevolution import CoevolutionConfig, CoevolutionWorld
from .multilevel import REGIMES


def _unit(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value) and 0 <= value <= 1


def _clip(value):
    return max(0., min(1., value))


@dataclass(frozen=True)
class ResistanceConfig(CoevolutionConfig):
    resistance_enabled: bool = True
    extraction_cap: int = 2
    extraction_favoritism: float = .5
    extraction_risk_weight: float = 1.5
    grievance_learning: float = .35
    grievance_decay: float = .1
    resistance_social_learning: float = .2
    resistance_network_degree: int = 4
    resistance_cross_group: float = .35
    resistance_norm_weight: float = 1.
    constitutional_voice_weight: float = 1.
    resistance_benefit: float = 8.
    resistance_cost: int = 1
    repression_cost: int = 1
    repression_fine: int = 1
    security_wage: int = 1
    security_capacity: int = 3
    concession_budget: int = 3
    transition_cost: int = 2
    capture_strength: float = .5

    def __post_init__(self):
        super().__post_init__()
        if type(self.resistance_enabled) is not bool:
            raise ValueError('resistance_enabled must be bool')
        for name in ('extraction_cap', 'resistance_network_degree', 'resistance_cost',
                     'repression_cost', 'repression_fine', 'security_wage', 'security_capacity',
                     'concession_budget', 'transition_cost'):
            if type(getattr(self, name)) is not int or getattr(self, name) < 0:
                raise ValueError(name + ' must be a nonnegative integer')
        for name in ('extraction_favoritism', 'grievance_learning', 'grievance_decay',
                     'resistance_social_learning', 'resistance_cross_group', 'capture_strength'):
            if not _unit(getattr(self, name)):
                raise ValueError(name + ' must lie in [0,1]')
        for name in ('extraction_risk_weight', 'resistance_norm_weight', 'constitutional_voice_weight', 'resistance_benefit'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < 0:
                raise ValueError(name + ' must be finite and nonnegative')


POLITICAL_METRICS = ('extraction_decisions', 'extraction_food', 'targeted_extraction_food',
    'concession_food', 'security_wages', 'repression_spending', 'security_contracts',
    'security_refusals', 'participation_opportunities', 'participations', 'participation_food',
    'free_riders', 'coalition_attempts', 'coalition_wins', 'replacements', 'regime_changes',
    'elite_captures', 'transition_food', 'transition_blocked', 'repression_fines',
    'political_births', 'political_deaths')


class ResistanceWorld(CoevolutionWorld):
    def __init__(self, seed=0, config=ResistanceConfig(), regimes=REGIMES,
                 initial_override=None, trait_override=None):
        if not isinstance(config, ResistanceConfig):
            raise ValueError('ResistanceWorld requires ResistanceConfig')
        self._resistance_ready = False
        self._resistance_in_step = False
        super().__init__(seed, config, regimes, initial_override, trait_override)
        # Independent of all inherited physical, genetic, identity, and cultural RNGs.
        self.resistance_rng = Random((seed << 32) + 0xAE5157)
        self.political_states = {pid: dict(grievance=0., resistance_norm=self.resistance_rng.uniform(.25, .75),
            last_join=False, last_burden=0, last_targeted=0, last_relief=0, last_repression=0)
            for pid in self.people}
        self.initial_political_states = {pid: dict(state) for pid, state in self.political_states.items()}
        self.initial_political_hash = hashlib.sha256(json.dumps(self.initial_political_states,
            sort_keys=True).encode()).hexdigest()
        self.resistance_metrics = dict.fromkeys(POLITICAL_METRICS, 0)
        self.resistance_events = []
        self.resistance_trajectories = []
        self.resistance_societies = [dict(society=si, last_extraction=0, last_participation=0,
            last_security=0, last_concession=0, replacements=0, elite_captures=0,
            extraction_food=0, repression_spending=0, transition_food=0) for si in range(3)]
        self.political_contacts = {}
        self._political_deaths = set()
        self._political_rents = dict.fromkeys(self.people, 0)
        if self.resistance_active:
            for bucket in ('political_organization', 'political_repression', 'political_transition'):
                self.outflows[bucket] = 0
        self._resistance_ready = True
        self.check()

    @property
    def resistance_active(self):
        return self.config.resistance_enabled

    def _political_event(self, event, **values):
        event_tick = max(self.tick, self._phase_tick) if self._resistance_in_step else self.tick
        self.resistance_events.append(dict(tick=event_tick, event=event, **values))

    def _sync_politics(self):
        for person in self.people.values():
            if person.pid not in self.political_states:
                # A learned norm is vertically transmitted; grievance is not inherited.
                norm = sum(self.political_states[p]['resistance_norm'] for p in person.parents) / len(person.parents)
                self.political_states[person.pid] = dict(grievance=0., resistance_norm=norm,
                    last_join=False, last_burden=0, last_targeted=0, last_relief=0, last_repression=0)
                self._political_rents[person.pid] = 0
                self.resistance_metrics['political_births'] += 1
                self._political_event('political_birth', pid=person.pid,
                    parents=list(person.parents), resistance_norm=norm, grievance=0.)
            if not person.alive and person.pid not in self._political_deaths:
                self._political_deaths.add(person.pid)
                self.resistance_metrics['political_deaths'] += 1
                self._political_event('political_death', pid=person.pid)

    def _kill(self, person, cause):
        super()._kill(person, cause)
        if self._resistance_ready and self.resistance_active:
            self._sync_politics()

    def _elites(self, society):
        s = self.societies[society]
        members = self.living(society=society, adult=True)
        owners = [p.pid for p in members if s['holdings'].get(p.pid, 0) > 0]
        ruler = s['controller']
        return sorted(set(owners + ([ruler] if any(p.pid == ruler for p in members) else [])))

    def _extraction_plan(self, society, levy, targeted):
        elites = self._elites(society)
        s = self.societies[society]
        ruler = self.people.get(s['controller'])
        payments, discrimination = {}, {}
        for person in self.living(society=society, adult=True):
            if person.pid in elites:
                continue
            preferred = bool(ruler and person.tag == ruler.tag)
            due = math.floor(levy * (1 - self.config.extraction_favoritism)) if targeted and preferred else levy
            payments[person.pid] = min(max(0, person.food - 2), due)
            # Extra burden relative to the favored-person schedule, not genotype.
            discrimination[person.pid] = (max(0, payments[person.pid] -
                min(max(0, person.food - 2), math.floor(levy * (1 - self.config.extraction_favoritism))))
                if targeted and not preferred else 0)
        total = sum(payments.values())
        receipts = dict.fromkeys(elites, 0)
        if elites:
            # Executive receives first residual; shares do not mint food.
            order = ([s['controller']] if s['controller'] in elites else []) + [pid for pid in elites if pid != s['controller']]
            for index in range(total):
                receipts[order[index % len(order)]] += 1
        return dict(levy=levy, targeted=targeted, payments=payments,
                    discrimination=discrimination, receipts=receipts, total=total)

    def _extract(self, society):
        s = self.societies[society]
        self._choose_controller(society)
        if not self.living(society=society, adult=True):
            return
        candidates = [self._extraction_plan(society, levy, targeted)
            for levy in range(self.config.extraction_cap + 1)
            for targeted in ((False, True) if levy and self.config.extraction_favoritism else (False,))]
        electorate = self.electorate(society)
        ballots = []
        totals = [0] * len(candidates)
        residents = self.living(society=society, adult=True)
        g = sum(self.political_states[p.pid]['grievance'] for p in residents) / len(residents)
        for voter, weight in electorate:
            scores = []
            for plan in candidates:
                own = plan['receipts'].get(voter.pid, 0) - plan['payments'].get(voter.pid, 0)
                # Executive/owner rents face a stipulated increasing unrest exposure.
                risk = self.config.extraction_risk_weight * g * plan['levy'] * plan['receipts'].get(voter.pid, 0)
                solidarity = self.preferences(voter.pid)['solidarity']
                social_cost = solidarity * sum(plan['discrimination'].values()) / max(1, len(residents))
                # A favored voter can prefer targeting, regardless of regime name.
                identity_value = (self.config.extraction_favoritism * sum(
                    amount for pid, amount in plan['discrimination'].items() if self.people[pid].tag != voter.tag)
                    / max(1, len(residents)))
                scores.append(own - risk - social_cost + identity_value)
            chosen = max(range(len(candidates)), key=lambda i: (scores[i], -i))
            totals[chosen] += weight
            ballots.append(dict(pid=voter.pid, weight=weight, choice=chosen, utilities=scores))
        chosen = max(range(len(candidates)), key=lambda i: (totals[i], -i))
        plan = candidates[chosen]
        before = {p.pid: p.food for p in residents}
        for pid, amount in plan['payments'].items():
            self.people[pid].food -= amount
            self.political_states[pid]['last_burden'] = amount
            self.political_states[pid]['last_targeted'] = plan['discrimination'][pid]
        for pid, amount in plan['receipts'].items():
            self.people[pid].food += amount
            self._political_rents[pid] += amount
        self.resistance_metrics['extraction_decisions'] += 1
        self.resistance_metrics['extraction_food'] += plan['total']
        self.resistance_metrics['targeted_extraction_food'] += sum(plan['discrimination'].values())
        ss = self.resistance_societies[society]
        ss['last_extraction'] = plan['total']
        ss['extraction_food'] += plan['total']
        self._political_event('extraction', society=society, regime=s['regime'],
            controller=s['controller'], plan=plan, candidates=candidates, ballots=ballots,
            selected=chosen, food_before=before)

    def _contacts(self, society):
        adults = self.living(society=society, adult=True)
        for person in adults:
            peers = [p for p in adults if p.pid != person.pid]
            selected = []
            for _ in range(min(self.config.resistance_network_degree, len(peers))):
                cross = self.resistance_rng.random() < self.config.resistance_cross_group
                pool = [p for p in peers if (p.group != person.group) == cross] or peers
                chosen = self.resistance_rng.choice(pool)
                selected.append(chosen.pid)
                peers.remove(chosen)
            self.political_contacts[person.pid] = selected

    def _learn_grievance(self, society):
        c = self.config
        previous = {pid: dict(state) for pid, state in self.political_states.items()}
        for person in self.living(society=society):
            state = self.political_states[person.pid]
            # Expressed grievance is public to incumbents (a strong information
            # assumption); resident willingness still uses sampled discussion.
            # Own actual loss, differential treatment, deprivation, and past coercion.
            observation = _clip(.5 * state['last_burden'] + .25 * state['last_targeted']
                + (.25 * (2 - min(2, person.nutrition)) if person.age > 0 else 0.)
                + .5 * state['last_repression'])
            old = state['grievance'] * (1 - c.grievance_decay)
            experienced = (1 - c.grievance_learning) * old + c.grievance_learning * observation
            contacts = self.political_contacts.get(person.pid, [])
            peer_g = sum(previous[pid]['grievance'] for pid in contacts) / len(contacts) if contacts else experienced
            rate = c.resistance_social_learning
            state['grievance'] = _clip((1 - rate) * experienced + rate * peer_g)
            peer_norm = sum(previous[pid]['resistance_norm'] for pid in contacts) / len(contacts) if contacts else state['resistance_norm']
            state['resistance_norm'] = _clip((1 - rate) * state['resistance_norm'] + rate * peer_norm)
            self._political_event('grievance_learning', society=society, pid=person.pid,
                observation=observation, previous_grievance=previous[person.pid]['grievance'],
                grievance=state['grievance'], resistance_norm=state['resistance_norm'],
                social_learning_rate=rate, norm_before=previous[person.pid]['resistance_norm'],
                peer_norm=peer_norm, peer_grievance=peer_g, experienced_grievance=experienced,
                contacts=list(contacts), own_group=person.group,
                contact_groups=[self.people[pid].group for pid in contacts],
                within_group_contacts=sum(self.people[pid].group == person.group for pid in contacts),
                cross_group_contacts=sum(self.people[pid].group != person.group for pid in contacts))
            state['last_repression'] = 0

    @staticmethod
    def contest_probability(supporters, loyal_security=0, elite_count=1):
        """A symmetric declared contest technology, not fitted political science."""
        if isinstance(supporters, bool) or not isinstance(supporters, (int, float)) or not math.isfinite(supporters) or supporters < 0:
            raise ValueError('supporters must be finite and nonnegative')
        if any(type(value) is not int or value < 0 for value in (loyal_security, elite_count)):
            raise ValueError('security and elite counts must be nonnegative integers')
        if supporters == 0:
            return 0.
        defense = 1 + loyal_security * 2 + elite_count * .25
        # Ratio form stays finite even for extremely large finite support.
        if supporters > defense:
            ratio = defense / supporters
            return 1 / (1 + ratio * ratio)
        ratio = supporters / defense
        return ratio * ratio / (1 + ratio * ratio)

    def participation_incentive(self, pid, society, peers=None, loyal_security=0):
        if type(society) is not int or not 0 <= society < len(self.societies):
            raise ValueError('society must be a valid integer index')
        if type(pid) is not int or pid not in self.people:
            raise ValueError('pid must identify a person')
        if type(loyal_security) is not int or loyal_security < 0:
            raise ValueError('loyal_security must be a nonnegative integer')
        person, c = self.people[pid], self.config
        if (person.society != society or not person.alive or person.age < c.maturity
                or pid == self.societies[society]['controller']):
            raise ValueError('participation actor must be a living adult non-incumbent resident')
        if loyal_security > max(0, len(self.living(society=society, adult=True)) - 2):
            raise ValueError('guard count exceeds other eligible resident adults')
        if peers is not None and not isinstance(peers, (list, tuple)):
            raise ValueError('peers must be a list or tuple of person IDs')
        contacts = self.political_contacts.get(pid, []) if peers is None else list(peers)
        if any(type(other) is not int or other not in self.people or other == pid
               or not self.people[other].alive or self.people[other].society != society
               or self.people[other].age < c.maturity for other in contacts):
            raise ValueError('contacts must be other living adult residents')
        if len(set(contacts)) != len(contacts):
            raise ValueError('contacts must be distinct')
        contacts = [other for other in contacts if other != self.societies[society]['controller']]
        # Public discussions reveal expressed grievance and previous participation,
        # never genes or hidden true willingness; unobserved residents extrapolated.
        q = (sum(.5 * self.political_states[other]['last_join'] +
                 .5 * self.political_states[other]['grievance'] for other in contacts) / len(contacts)
             if contacts else 0.)
        n = max(0, len(self.living(society=society, adult=True)) - 2 - loyal_security)
        elite_count = len(self._elites(society))
        p_join = p_abstain = 0.
        for k in range(n + 1):
            mass = math.comb(n, k) * q ** k * (1 - q) ** (n - k)
            p_abstain += mass * self.contest_probability(k, loyal_security, elite_count)
            p_join += mass * self.contest_probability(k + 1, loyal_security, elite_count)
        marginal = max(0., p_join - p_abstain)
        state = self.political_states[pid]
        benefit = c.resistance_benefit * state['grievance'] - 2 * self._political_rents.get(pid, 0)
        expressive = c.resistance_norm_weight * state['resistance_norm'] * state['grievance']
        sanction_cap = min(c.repression_fine, max(0, person.food - c.resistance_cost - 2))
        sanction = ((1 - p_join) * sanction_cap if loyal_security else 0.)
        return dict(pid=pid, belief=q, p_join=p_join, p_abstain=p_abstain,
            marginal_pivotality=marginal, benefit=benefit, expressive=expressive,
            cost=c.resistance_cost, sanction_cap=sanction_cap, expected_sanction=sanction,
            net=marginal * benefit + expressive - c.resistance_cost - sanction,
            affordable=person.food >= 2 + c.resistance_cost)

    def _elite_funding(self, society, amount):
        ruler = self.societies[society]['controller']
        available = {}
        for pid in self._elites(society):
            surplus = max(0, self.people[pid].food - 2)
            # Owners need a declared continuity stake to finance another ruler.
            # This bounded willingness budget is not a solved bargaining game.
            loyalty_budget = max(0, math.floor(2 * self._political_rents[pid] -
                self.config.resistance_benefit * self.political_states[pid]['grievance']))
            available[pid] = surplus if pid == ruler else min(surplus, loyalty_budget)
        if sum(available.values()) < amount:
            return None
        result = {}
        for pid in sorted(available, key=lambda pid: (-available[pid], pid)):
            take = min(amount, available[pid])
            if take:
                result[pid] = take
                amount -= take
            if not amount:
                break
        return result

    def _pay_elites(self, funding):
        for pid, amount in funding.items():
            if self.people[pid].food < amount + 2:
                raise RuntimeError('stale elite funding plan')
            self.people[pid].food -= amount

    def _respond(self, society):
        c, s = self.config, self.societies[society]
        elites = self._elites(society)
        adults = self.living(society=society, adult=True)
        ss = self.resistance_societies[society]
        if not adults or not elites:
            return []
        opposition = [p for p in adults if p.pid != s['controller']]
        expected = sum(self.political_states[p.pid]['grievance'] * .5 for p in opposition)
        threat = self.contest_probability(expected, 0, len(elites))
        stakes = 1 + sum(self._political_rents[pid] for pid in elites)
        # Evaluate actual feasible purchases; no free security/concession effect.
        choices = [dict(kind='none', score=0., funding={})]
        eligible = sorted((p for p in opposition if p.pid not in elites),
            key=lambda p: (self.political_states[p.pid]['grievance'], p.pid))
        guards = []
        for guard in (eligible if c.security_capacity else []):
            grievance = self.political_states[guard.pid]['grievance']
            without = self.contest_probability(expected, len(guards), len(elites))
            with_guard = self.contest_probability(expected, len(guards) + 1, len(elites))
            # A guard can also free ride on reform; only its incremental defense
            # effect and forgone joining option enter acceptance, never full pB.
            reform_value = c.resistance_benefit * grievance - 2 * self._political_rents[guard.pid]
            joining_forecast = self.participation_incentive(guard.pid, society,
                peers=[pid for pid in self.political_contacts.get(guard.pid, []) if pid not in guards],
                loyal_security=len(guards))
            joining_option = max(0., joining_forecast['net']) if joining_forecast['affordable'] else 0.
            alternative = (without - with_guard) * reform_value + joining_option
            loyal_value = c.security_wage
            willing = loyal_value >= alternative
            self._political_event('security_offer', society=society, pid=guard.pid,
                wage=c.security_wage, loyal_value=loyal_value, alternative=alternative,
                marginal_defense=without - with_guard, joining_option=joining_option, willing=willing)
            self.resistance_metrics['security_refusals'] += int(not willing)
            if willing:
                guards.append(guard.pid)
            if len(guards) >= c.security_capacity:
                break
        guards = guards[:c.security_capacity]
        for count in range(1, len(guards) + 1):
            amount = count * (c.security_wage + c.repression_cost)
            funding = self._elite_funding(society, amount)
            if funding is not None:
                avoided = threat - self.contest_probability(expected, count, len(elites))
                choices.append(dict(kind='security', score=stakes * avoided - amount,
                    funding=funding, guards=guards[:count], amount=amount))
        needy = sorted((p for p in opposition if p.pid not in elites),
            key=lambda p: (-self.political_states[p.pid]['grievance'], p.food, p.pid))
        for amount in range(1, c.concession_budget + 1):
            funding = self._elite_funding(society, amount)
            if funding is None or not needy:
                continue
            transfers = dict.fromkeys((p.pid for p in needy), 0)
            for i in range(amount):
                transfers[needy[i % len(needy)].pid] += 1
            expected_after = sum(max(0., self.political_states[p.pid]['grievance'] -
                .25 * transfers.get(p.pid, 0)) * .5 for p in opposition)
            avoided = threat - self.contest_probability(expected_after, 0, len(elites))
            choices.append(dict(kind='concession', score=stakes * avoided - amount,
                funding=funding, transfers=transfers, amount=amount))
        # Executive response from its own coalition's funds; not public-tax consent.
        chosen = max(choices, key=lambda choice: choice['score'])
        self._pay_elites(chosen['funding'])
        if chosen['kind'] == 'security':
            for pid in chosen['guards']:
                self.people[pid].food += c.security_wage
            wages = len(chosen['guards']) * c.security_wage
            spending = len(chosen['guards']) * c.repression_cost
            self.outflows['political_repression'] += spending
            self.resistance_metrics['security_wages'] += wages
            self.resistance_metrics['repression_spending'] += spending
            self.resistance_metrics['security_contracts'] += len(chosen['guards'])
            ss['repression_spending'] += spending
            ss['last_security'] = len(chosen['guards'])
        elif chosen['kind'] == 'concession':
            for pid, amount in chosen['transfers'].items():
                self.people[pid].food += amount
                state = self.political_states[pid]
                state['last_relief'] += amount
                state['grievance'] = max(0., state['grievance'] - .25 * amount)
            self.resistance_metrics['concession_food'] += chosen['amount']
            ss['last_concession'] = chosen['amount']
        self._political_event('ruler_response', society=society, threat=threat,
            stakes=stakes, candidates=choices, selected=chosen)
        return chosen.get('guards', [])

    def _replacement(self, society, coalition):
        c, s = self.config, self.societies[society]
        old_controller, old_regime = s['controller'], s['regime']
        old_elites = self._elites(society)
        # Successful challengers gain access to the treasury; costs are real.
        bank = min(c.transition_cost, s['bank'])
        remaining = c.transition_cost - bank
        funding = {}
        for pid in sorted(coalition, key=lambda pid: (-self.people[pid].food, pid)):
            take = min(remaining, max(0, self.people[pid].food - 2))
            funding[pid] = take
            remaining -= take
        if remaining:
            self.resistance_metrics['transition_blocked'] += 1
            self._political_event('replacement', society=society, installed=False,
                old_controller=old_controller, old_regime=old_regime, transition_paid=0,
                reason='unfunded_transition', coalition=list(coalition))
            return False
        s['bank'] -= bank
        for pid, amount in funding.items():
            self.people[pid].food -= amount
        self.outflows['political_transition'] += c.transition_cost
        self.resistance_metrics['transition_food'] += c.transition_cost
        ss = self.resistance_societies[society]
        ss['transition_food'] += c.transition_cost
        influence = {pid: 1 + c.capture_strength * max(0, self.people[pid].food - 2) for pid in coalition}
        successor = max(coalition, key=lambda pid: (influence[pid],
            self.political_states[pid]['resistance_norm'], -pid))
        # Every constitutional destination is feasible, including another autocrat.
        # Coalition voice competes with material control. Norm preference is for
        # concrete franchise coverage, not a regime's name or productivity.
        adult_population = len(self.living(society=society, adult=True))
        eligible_shares = sum(s['holdings'].get(p.pid, 0) for p in self.living(adult=True))
        local_owners = sum(s['holdings'].get(p.pid, 0) > 0 for p in self.living(society=society, adult=True))
        coverage = dict(resident_vote=1., neo_monarchy=local_owners / max(1, adult_population),
                        hereditary=1 / max(1, adult_population))
        ballots, totals = [], dict.fromkeys(REGIMES, 0.)
        equal_totals = dict.fromkeys(REGIMES, 0)
        for pid in coalition:
            voice = {'resident_vote': 1 / max(1, len(self.living(society=society, adult=True))),
                'neo_monarchy': s['holdings'].get(pid, 0) / max(1, eligible_shares),
                'hereditary': float(pid == successor)}
            # Learned anti-domination norm values broad voice as well as own power.
            norm = self.political_states[pid]['resistance_norm']
            values = {regime: voice[regime] + c.constitutional_voice_weight * norm * coverage[regime] for regime in REGIMES}
            vote = max(REGIMES, key=lambda regime: (values[regime], -REGIMES.index(regime)))
            totals[vote] += influence[pid]
            equal_totals[vote] += 1
            ballots.append(dict(pid=pid, influence=influence[pid], utilities=values, vote=vote))
        regime = max(REGIMES, key=lambda name: (totals[name], -REGIMES.index(name)))
        s['controller'] = successor
        s['controller_turnovers'] += int(successor != old_controller)
        s['regime'] = regime
        # Political origins tracked separately from inherited imitation lineages.
        equal_choice = max(REGIMES, key=lambda name: (equal_totals[name], -REGIMES.index(name)))
        # Conservative operational capture: resources overturn the same
        # coalition's equal ballot in favor of a narrower resident franchise.
        captured = regime != equal_choice and coverage[regime] < coverage[equal_choice]
        self.resistance_metrics['replacements'] += 1
        self.resistance_metrics['regime_changes'] += int(regime != old_regime)
        self.resistance_metrics['elite_captures'] += int(captured)
        ss['replacements'] += 1
        ss['elite_captures'] += int(captured)
        # Political turnover changes expectations, not memories or innate traits.
        self._political_event('replacement', society=society, installed=True,
            old_controller=old_controller, controller=successor, old_regime=old_regime,
            regime=regime, regime_changed=regime != old_regime, elite_capture=captured,
            transition_paid=c.transition_cost, bank_paid=bank, private_paid=funding,
            coalition=list(coalition), ballots=ballots, equal_ballot_regime=equal_choice,
            franchise_coverage=coverage, retained_old_elite=successor in old_elites)
        return True

    def _mobilize(self, society, guards):
        s, c = self.societies[society], self.config
        adults = self.living(society=society, adult=True)
        # Simultaneous decisions: no actor sees this turn's uncommitted choices.
        choices = [self.participation_incentive(p.pid, society,
                    peers=[pid for pid in self.political_contacts.get(p.pid, []) if pid not in guards],
                    loyal_security=len(guards))
                   for p in adults if p.pid != s['controller'] and p.pid not in guards]
        coalition = []
        for choice in choices:
            self.resistance_metrics['participation_opportunities'] += 1
            join = choice['affordable'] and choice['net'] > 0
            choice['joined'] = bool(join)
            if join:
                coalition.append(choice['pid'])
                self.people[choice['pid']].food -= c.resistance_cost
                self.outflows['political_organization'] += c.resistance_cost
                self.resistance_metrics['participations'] += 1
                self.resistance_metrics['participation_food'] += c.resistance_cost
            elif choice['affordable'] and choice['benefit'] > 0:
                self.resistance_metrics['free_riders'] += 1
            self._political_event('participation', society=society, **choice)
        for person in adults:
            self.political_states[person.pid]['last_join'] = person.pid in coalition
        self.resistance_societies[society]['last_participation'] = len(coalition)
        if not coalition:
            return
        self.resistance_metrics['coalition_attempts'] += 1
        probability = self.contest_probability(len(coalition), len(guards), len(self._elites(society)))
        won = self.resistance_rng.random() < probability
        installed = False
        self.resistance_metrics['coalition_wins'] += int(won)
        if won:
            installed = self._replacement(society, coalition)
        elif guards:
            for pid in coalition:
                # Nonlethal surplus-only sanction: no post-Price selection death.
                amount = min(c.repression_fine, max(0, self.people[pid].food - 2))
                self.people[pid].food -= amount
                self.people[s['controller']].food += amount
                self.political_states[pid]['last_repression'] += amount
                self.resistance_metrics['repression_fines'] += amount
                self._political_event('repression_fine', society=society, pid=pid,
                    recipient=s['controller'], amount=amount)
        self._political_event('coalition_contest', society=society, participants=coalition,
            guards=list(guards), probability=probability, won=won, installed=installed)

    def _political_snapshot(self, society):
        people = self.living(society=society)
        adults = self.living(society=society, adult=True)
        return dict(self.resistance_societies[society], tick=self.tick,
            initial_regime=self.societies[society]['initial_regime'],
            regime=self.societies[society]['regime'], controller=self.societies[society]['controller'],
            population=len(people), adults=len(adults),
            private_food=sum(p.food for p in people), food_consumed=self.societies[society]['food_consumed'],
            maintenance_need=self.societies[society]['maintenance_need'],
            grievance_mean=sum(self.political_states[p.pid]['grievance'] for p in people) / len(people) if people else None,
            resistance_norm_mean=sum(self.political_states[p.pid]['resistance_norm'] for p in people) / len(people) if people else None)

    def step(self):
        if not self.resistance_active:
            return super().step()
        before = [(s['regime'], s['controller'], s['institutional_adoptions']) for s in self.societies]
        self._resistance_in_step = True
        try:
            super().step()
            self._sync_politics()
            for society, old in enumerate(before):
                s = self.societies[society]
                if (s['regime'], s['controller']) != old[:2]:
                    self._political_event('inherited_governance_change', society=society,
                        old_regime=old[0], regime=s['regime'], old_controller=old[1], controller=s['controller'],
                        institutional_copy=s['institutional_adoptions'] > old[2])
            for state in self.political_states.values():
                for name in ('last_burden', 'last_targeted', 'last_relief'):
                    state[name] = 0
            self._political_rents = dict.fromkeys(self.people, 0)
            self.political_contacts = {}
            for society in range(3):
                for name in ('last_extraction', 'last_participation', 'last_security', 'last_concession'):
                    self.resistance_societies[society][name] = 0
                self._extract(society)
                self._contacts(society)
                self._learn_grievance(society)
                guards = self._respond(society)
                self._mobilize(society, guards)
                self.resistance_trajectories.append(self._political_snapshot(society))
            # Ancestor traces are written before this layer. Refresh end-of-tick
            # stock fields only; event histories retain their own phase semantics.
            if self.config.trace and self.rows:
                self.rows[-1].update(inventory=self.inventory(), outflows=dict(self.outflows),
                    regimes=[s['regime'] for s in self.societies])
            if self.config.trace:
                for row in self.group_trajectories:
                    if row['tick'] == self.tick:
                        row['private_food'] = sum(p.food for p in self.living(group=row['group']))
        finally:
            self._resistance_in_step = False
        self.check()

    def check(self):
        super().check()
        if not self._resistance_ready or not self.resistance_active or self._resistance_in_step:
            return
        if set(self.political_states) != set(self.people):
            raise RuntimeError('missing political cultural record')
        for state in self.political_states.values():
            if not _unit(state['grievance']) or not _unit(state['resistance_norm']):
                raise RuntimeError('invalid political culture')
            if type(state['last_join']) is not bool or any(type(state[name]) is not int or state[name] < 0
                    for name in ('last_burden', 'last_targeted', 'last_relief', 'last_repression')):
                raise RuntimeError('invalid political event memory')
        m = self.resistance_metrics
        if m['political_births'] != sum(s['births'] for s in self.societies) or m['political_deaths'] != sum(s['deaths'] for s in self.societies):
            raise RuntimeError('political demographic event mismatch')
        for bucket, metric in (('political_organization', 'participation_food'),
                ('political_repression', 'repression_spending'), ('political_transition', 'transition_food')):
            if self.outflows[bucket] != m[metric]:
                raise RuntimeError('political funding event mismatch')
        if not m['replacements'] <= m['coalition_wins'] <= m['coalition_attempts'] or m['elite_captures'] > m['replacements']:
            raise RuntimeError('political replacement event mismatch')
        if m['replacements'] != sum(x['replacements'] for x in self.resistance_societies):
            raise RuntimeError('political society replacement mismatch')
        for pid, contacts in self.political_contacts.items():
            if pid in contacts or len(set(contacts)) != len(contacts) or any(
                    self.people[other].society != self.people[pid].society for other in contacts):
                raise RuntimeError('invalid political network')

    def report(self):
        report = super().report()
        report.update(model='internal_political_resistance_v0.8', resistance_active=self.resistance_active,
            initial_political_hash=self.initial_political_hash,
            initial_political_states={pid: dict(value) for pid, value in self.initial_political_states.items()},
            political_states={pid: dict(value) for pid, value in self.political_states.items()},
            resistance_metrics=dict(self.resistance_metrics), resistance_events=list(self.resistance_events),
            political_contacts={pid: list(peers) for pid, peers in self.political_contacts.items()},
            resistance_societies=[self._political_snapshot(si) for si in range(3)] if self.resistance_active else [],
            resistance_trajectories=list(self.resistance_trajectories))
        report['limits'].extend([
            'v0.8 resistance is learned grievance and cultural norm, not a genetic anti-domination trait; inherited v0.7 loci remain separate and verification is never fairness',
            'Extra political extraction is a real transfer only from adult private food above a two-unit floor; baseline public allocation and executive diversion remain distinct inherited mechanisms',
            'Favoritism uses arbitrary inherited social tags; no tag determines ability, innate cooperation, grievance sensitivity or political preferences; chance founder correlations can occur',
            'Political choices use stipulated myopic utilities, not equilibrium optimization or empirical forecasts; expressed grievance is a public census for rulers, while residents extrapolate willingness from sampled contacts',
            'Expected reform benefit is a subjective grievance-scaled aspiration, not a measured forecast of the eventual constitution; actors can mistakenly expect liberation',
            'The free_riders counter denotes solvent positive-aspiration abstainers, not an identified motive or proof that they actually benefited; risk and coordination failure can explain abstention',
            'Participation prices only the marginal change in expected contest success, plus an explicitly separate expressive cultural payoff; benefits accrue to abstainers too, allowing free riding',
            'Contest defense includes a fixed institutional-inertia term plus incumbent coalition size, not food-funded force; only the extra guard term is purchased',
            'Security and concessions are purchased from incumbent elite private stores; willingness compares wages/rents with a declared alternative, not perfectly effective coercion or an ethnic military essence',
            'Fines are nonlethal surplus transfers after failed paid-security contests; no execution, imprisonment, clandestine cells, multi-coalition bargaining, or work displacement is modeled',
            'Replacement requires a funded transition and a coalition constitutional ballot with resource-weighted influence; cultural norms explicitly value concrete franchise coverage as well as own formal voice; no procedure has a production bonus',
            'Elite capture is operationally a resource-weighted constitutional choice that overturns the same coalition equal ballot for a narrower resident franchise; inherited old elites, concentration and subsequent extraction are reported separately, not automatically called capture',
            'Coalition victory probabilities, grievance weights, norm learning and capture influence are uncalibrated hypotheses; low participation, durable autocracy or democratization in a run are not real-world inevitabilities or ESS evidence',
            'Inherited baseline ruler accountability still uses its v0.4 detection rule, which is distinct from this layer\'s explicitly funded political security; institutional copying can also change regimes and is separately logged',
            'Politics follows completed production, meals, demography, conflict, and Price accounting; it affects subsequent food budgets but adds no post-accounting death or biological transmission',
        ])
        return report


def run(seed=0, config=ResistanceConfig(), regimes=REGIMES, initial_override=None, trait_override=None):
    world = ResistanceWorld(seed, config, regimes, initial_override, trait_override)
    for _ in range(config.horizon):
        world.step()
    return world.report()
