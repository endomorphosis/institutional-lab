"""Conserved conflict extension of the v0.4 resource/demographic world.

Labels are synthetic social identities, NOT human races or behavioral genes.
The extension runs before inherited production each tick. Combatants forgo that
production opportunity. All conflict fees are actual food outflows; aid, loot,
fines and estates are transfers. Identities do not give productive/combat bonuses.
"""
from dataclasses import asdict, dataclass
import hashlib
import json
import math
from random import Random

from .multilevel import REGIMES, StressConfig, StressWorld


@dataclass(frozen=True)
class ConflictConfig(StressConfig):
    conflict_enabled: bool = True
    interpersonal_enabled: bool = True
    raids_enabled: bool = True
    identity_alignment: str = 'crosscut'
    ancestry_bias: float = .4
    ideology_bias: float = .3
    organization_bias: float = .3
    ingroup_aid_bias: float = 1.
    outgroup_hostility: float = 0.
    aid_probability: float = .35
    aid_amount: int = 2
    theft_probability: float = .2
    theft_amount: int = 6
    theft_cost: int = 1
    theft_penalty: int = 1
    defense_investment: int = 1
    defense_effectiveness: float = 1.
    raid_probability: float = .35
    raid_cost: int = 2
    raid_loot_cap: int = 12
    raid_party_size: int = 3
    casualty_probability: float = .1
    casualty_aversion: float = 2.
    verification_scope: str = 'badge_claims'
    verification_probability: float = .5
    verification_accuracy: float = .9
    verification_cost: int = 1
    badge_spoof_probability: float = .25
    badge_cost: int = 1
    ideology_learning: float = .05
    organization_learning: float = .05
    cross_group_contact: float = .25
    harvest_participation_by_society: tuple = (1., 1., 1.)
    raid_probability_by_society: tuple | None = None
    theft_probability_by_society: tuple | None = None

    def __post_init__(self):
        super().__post_init__()
        for name in ('conflict_enabled', 'interpersonal_enabled', 'raids_enabled'):
            if type(getattr(self, name)) is not bool:
                raise ValueError(name + ' must be bool')
        if self.verification_scope not in ('badge_claims', 'all_recipients'):
            raise ValueError('verification_scope must be badge_claims or all_recipients')
        if self.identity_alignment not in ('crosscut', 'aligned'):
            raise ValueError('identity_alignment must be crosscut or aligned')
        for name in ('ancestry_bias', 'ideology_bias', 'organization_bias',
                     'ingroup_aid_bias', 'outgroup_hostility', 'aid_probability',
                     'theft_probability', 'raid_probability', 'casualty_probability',
                     'verification_probability', 'verification_accuracy',
                     'badge_spoof_probability', 'ideology_learning',
                     'organization_learning', 'cross_group_contact'):
            x = getattr(self, name)
            if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or not 0 <= x <= 1:
                raise ValueError(name + ' must lie in [0,1]')
        for name in ('aid_amount', 'theft_amount', 'theft_cost', 'theft_penalty',
                     'defense_investment', 'raid_cost', 'raid_loot_cap',
                     'verification_cost', 'badge_cost'):
            if type(getattr(self, name)) is not int or getattr(self, name) < 0:
                raise ValueError(name + ' must be a nonnegative integer')
        if type(self.raid_party_size) is not int or self.raid_party_size < 1:
            raise ValueError('raid_party_size must be a positive integer')
        for name in ('defense_effectiveness', 'casualty_aversion'):
            x = getattr(self, name)
            if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or x < 0:
                raise ValueError(name + ' must be finite and nonnegative')
        for name in ('harvest_participation_by_society', 'raid_probability_by_society', 'theft_probability_by_society'):
            values = getattr(self, name)
            if values is None and name != 'harvest_participation_by_society':
                continue
            if not isinstance(values, tuple) or len(values) != 3 or any(
                isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x) or not 0 <= x <= 1 for x in values
            ):
                raise ValueError(name + ' must be a three-probability tuple')


@dataclass
class Identity:
    ancestry: int
    ideology: int
    organization: int
    badge: bool = False
    spoofed: bool = False
    reputation: float = .5
    observations: int = 0


METRICS = (
    'aid_transfers', 'aid_food', 'theft_attempts', 'theft_successes', 'stolen_food',
    'theft_fines', 'raid_opportunities', 'raids', 'raid_successes', 'raid_loot',
    'combat_deaths', 'defense_spending', 'verification_checks',
    'verification_rejections', 'verification_false_positives',
    'verification_false_negatives', 'verification_unknown_checks',
    'verification_unknown_accepts', 'verification_unknown_rejections',
    'verification_skipped_unbadged',
    'spoofed_badges', 'honest_badges',
    'spoof_aid_food', 'identity_changes', 'organization_changes',
    'conflict_work_displacement', 'harvest_intervention_displacement',
    'raid_peace_choices', 'raid_unaffordable',
)
GROUP_METRICS = (
    'aid_in', 'aid_out', 'theft_loot_in', 'theft_loot_out', 'raid_loot_in',
    'raid_loot_out', 'attack_costs', 'defense_costs', 'casualties', 'raids',
    'times_raided', 'role_switches', 'own_harvest', 'work_displaced',
)
CONFLICT_OUTFLOWS = ('conflict_defense', 'conflict_theft', 'conflict_raid',
                     'conflict_badges', 'conflict_verification')


class ConflictWorld(StressWorld):
    def __init__(self, seed=0, config=ConflictConfig(), regimes=REGIMES, initial_override=None):
        if not isinstance(config, ConflictConfig):
            raise ValueError('ConflictWorld requires ConflictConfig')
        super().__init__(seed, config, regimes, initial_override)
        # Independent stream: neutral labels/configuration cannot change the
        # inherited RNG stream, and conflict-disabled runs reproduce v0.4 exactly.
        self.conflict_rng = Random((seed << 32) + 0xC0F11C7)
        tags = [p.tag for p in self.people.values()]
        ideologies, organizations = tags[:], tags[:]
        self.conflict_rng.shuffle(ideologies)
        self.conflict_rng.shuffle(organizations)
        if config.identity_alignment == 'aligned':
            ideologies, organizations = tags[:], tags[:]
        self.identities = {p.pid: Identity(p.tag, ideologies[i], organizations[i])
                           for i, p in enumerate(self.people.values())}
        self.initial_identity_hash = hashlib.sha256(json.dumps(
            {pid: asdict(x) for pid, x in self.identities.items()}, sort_keys=True
        ).encode()).hexdigest()
        self.initial_identity_counts = self._identity_counts()
        self.conflict_metrics = dict.fromkeys(METRICS, 0)
        self.group_conflict = [dict(group=i, **dict.fromkeys(GROUP_METRICS, 0)) for i in range(len(self.groups))]
        self.conflict_events = []
        self.group_trajectories = []
        self._displaced = set()
        self._harvest_excluded = set()
        self._personal_defense = {}
        self._group_defense = dict.fromkeys(range(len(self.groups)), 0)
        self._prior_roles = {}
        self._phase_tick = 0
        self._recent_contribution = {pid: None for pid in self.people}
        self._worked_this_tick = set()
        self._tick_raiders, self._tick_raided = set(), set()
        if config.conflict_enabled:
            self.outflows.update(dict.fromkeys(CONFLICT_OUTFLOWS, 0))
        self.check()

    def _identity_counts(self):
        return {axis: {str(value): sum(getattr(x, axis) == value for pid, x in self.identities.items() if self.people[pid].alive)
                       for value in range(4)} for axis in ('ancestry', 'ideology', 'organization')}

    def _event(self, kind, **values):
        if not self.config.conflict_enabled:
            return
        self.conflict_events.append(dict(tick=self._phase_tick, event=kind, **values))

    def affinity(self, first, second):
        """Weighted social similarity; a zero-weight intervention is neutral."""
        a, b = self.identities[first], self.identities[second]
        c = self.config
        weights = (c.ancestry_bias, c.ideology_bias, c.organization_bias)
        total = sum(weights)
        if not total:
            return .5
        return sum(w * (getattr(a, axis) == getattr(b, axis)) for w, axis in
                   zip(weights, ('ancestry', 'ideology', 'organization'))) / total

    def _weighted_choice(self, choices, weights):
        return self.conflict_rng.choices(choices, weights=weights, k=1)[0]

    def _observe(self, pid, cooperation):
        identity = self.identities[pid]
        identity.reputation = .75 * identity.reputation + .25 * int(cooperation)
        identity.observations += 1

    def _pay(self, people, amount, bucket, purpose, reserve=2):
        """Atomic full payment from willing participants' private surplus."""
        if amount < 0 or type(amount) is not int:
            raise ValueError('payment must be a nonnegative integer')
        if sum(max(0, p.food - reserve) for p in people) < amount:
            return False
        remaining, payers = amount, []
        for person in people:
            paid = min(remaining, max(0, person.food - reserve))
            if paid:
                person.food -= paid
                payers.append(dict(pid=person.pid, group=person.group, food=paid))
                remaining -= paid
                if bucket in ('conflict_theft', 'conflict_raid'):
                    self.group_conflict[person.group]['attack_costs'] += paid
            if not remaining:
                break
        self.outflows[bucket] += amount
        self._event('cost', purpose=purpose, bucket=bucket, food=amount, payers=payers)
        return True

    def _prepare_defense(self):
        c = self.config
        self._personal_defense = {}
        self._group_defense = dict.fromkeys(range(len(self.groups)), 0)
        for person in self.living(adult=True):
            if person.hunger >= 2:
                continue
            amount = min(c.defense_investment, max(0, person.food - 2))
            if not amount:
                continue
            if self._pay([person], amount, 'conflict_defense', 'guard'):
                self._personal_defense[person.pid] = amount
                self._group_defense[person.group] += amount
                self.conflict_metrics['defense_spending'] += amount
                self.group_conflict[person.group]['defense_costs'] += amount

    def _badges(self):
        c, rng = self.config, self.conflict_rng
        for person in self.living(adult=True):
            identity = self.identities[person.pid]
            identity.badge, identity.spoofed = False, False
            genuine = self._recent_contribution.get(person.pid) is True
            spoof = not genuine and rng.random() < c.badge_spoof_probability
            if (genuine or spoof) and self._pay([person], c.badge_cost, 'conflict_badges', 'badge'):
                identity.badge, identity.spoofed = True, spoof
                self.conflict_metrics['spoofed_badges' if spoof else 'honest_badges'] += 1
                self._event('badge', pid=person.pid, genuine=genuine, spoofed=spoof,
                            contribution_evidence=self._recent_contribution.get(person.pid))

    def _verify(self, donor, recipient):
        """Costly noisy observation of previous public contribution, not genes.

        False positives reject genuine recent contributors. No check means the
        visible badge/reputation remains a fallible signal, not certified truth.
        """
        c, rng = self.config, self.conflict_rng
        if c.verification_scope == 'badge_claims' and not self.identities[recipient.pid].badge:
            self.conflict_metrics['verification_skipped_unbadged'] += 1
            return True
        if rng.random() >= c.verification_probability:
            return True
        if not self._pay([donor], c.verification_cost, 'conflict_verification', 'verification'):
            return True
        evidence = self._recent_contribution.get(recipient.pid)
        genuine = evidence is True
        accepted = genuine if rng.random() < c.verification_accuracy else not genuine
        self.conflict_metrics['verification_checks'] += 1
        self.conflict_metrics['verification_rejections'] += int(not accepted)
        self.conflict_metrics['verification_false_positives'] += int(genuine and not accepted)
        self.conflict_metrics['verification_false_negatives'] += int(evidence is False and accepted)
        self.conflict_metrics['verification_unknown_checks'] += int(evidence is None)
        self.conflict_metrics['verification_unknown_accepts'] += int(evidence is None and accepted)
        self.conflict_metrics['verification_unknown_rejections'] += int(evidence is None and not accepted)
        self._event('verification', donor=donor.pid, recipient=recipient.pid,
                    genuine=genuine, accepted=accepted,
                    contribution_evidence=self._recent_contribution.get(recipient.pid))
        return accepted

    def _aid(self, donor, recipient):
        c = self.config
        identity = self.identities[recipient.pid]
        trust = max(identity.reputation, .8 if identity.badge else 0.)
        # C/F/E/D are the inherited world's CULTURAL policies. They can copy
        # better-fed peers in v0.4; identity labels never assign those policies.
        culture_factor = {'C': 1., 'F': trust, 'E': 1., 'D': .15}[donor.culture]
        favoritism = 1 - c.ingroup_aid_bias * (1 - self.affinity(donor.pid, recipient.pid))
        probability = c.aid_probability * culture_factor * (.25 + .75 * favoritism)
        if self.conflict_rng.random() >= probability or donor.food <= 2:
            return False
        if not self._verify(donor, recipient):
            return False
        # Aid moves existing food; scarce donors do not give their reserved meal.
        amount = min(c.aid_amount, max(0, donor.food - 2), max(0, 4 - recipient.food))
        if not amount:
            return False
        donor.food -= amount
        recipient.food += amount
        self.conflict_metrics['aid_transfers'] += 1
        self.conflict_metrics['aid_food'] += amount
        if identity.spoofed:
            self.conflict_metrics['spoof_aid_food'] += amount
        self.group_conflict[donor.group]['aid_out'] += amount
        self.group_conflict[recipient.group]['aid_in'] += amount
        self._observe(donor.pid, True)
        self._event('aid', donor=donor.pid, recipient=recipient.pid, food=amount,
                    affinity=self.affinity(donor.pid, recipient.pid), spoofed_recipient=identity.spoofed)
        return True

    def theft_expected_net(self, actor, target):
        c = self.config
        defense = c.defense_effectiveness * self._personal_defense.get(target.pid, 0)
        probability = 1 / (2 + defense)
        loot = min(c.theft_amount, target.food)
        net = probability * loot - c.theft_cost - (1 - probability) * min(c.theft_penalty, max(0, actor.food - c.theft_cost))
        return net, probability, loot

    def _theft(self, actor, target):
        net, probability, _ = self.theft_expected_net(actor, target)
        if net <= 0 or not self._pay([actor], self.config.theft_cost, 'conflict_theft', 'theft'):
            return False
        self.conflict_metrics['theft_attempts'] += 1
        success = self.conflict_rng.random() < probability
        amount = min(self.config.theft_amount, target.food) if success else 0
        if amount:
            target.food -= amount
            actor.food += amount
            self.conflict_metrics['stolen_food'] += amount
            self.group_conflict[actor.group]['theft_loot_in'] += amount
            self.group_conflict[target.group]['theft_loot_out'] += amount
        fine = 0
        if not success:
            fine = min(self.config.theft_penalty, actor.food)
            actor.food -= fine
            target.food += fine
            self.conflict_metrics['theft_fines'] += fine
        self.conflict_metrics['theft_successes'] += int(success)
        self._observe(actor.pid, False)
        self._event('theft', actor=actor.pid, target=target.pid, expected_net=net,
                    success_probability=probability, success=success, food=amount, fine=fine)
        return True

    def _interpersonal(self):
        c, rng = self.config, self.conflict_rng
        self._badges()
        actors = self.living(adult=True)
        rng.shuffle(actors)
        for actor in actors:
            if actor.hunger >= 2:
                continue
            cross = rng.random() < c.cross_group_contact
            peers = [p for p in self.living() if p.pid != actor.pid and (cross or p.group == actor.group)]
            if not peers:
                continue
            # Contact and aid need weighting do not automatically imply hostility.
            needy = [p for p in peers if p.food < 4]
            if needy:
                target = self._weighted_choice(needy, [1 + self.identities[p.pid].reputation +
                                                       int(self.identities[p.pid].badge) for p in needy])
                if self._aid(actor, target):
                    continue
            rate = c.theft_probability if c.theft_probability_by_society is None else c.theft_probability_by_society[actor.society]
            if rng.random() >= rate:
                continue
            targets = [p for p in peers if p.food > 0]
            if targets:
                target = self._weighted_choice(targets, [p.food * (1 + c.outgroup_hostility *
                                                      (1 - self.affinity(actor.pid, p.pid))) for p in targets])
                self._theft(actor, target)

    def raid_expected_net(self, party, target_group):
        c = self.config
        defenders = [p for p in self.living(group=target_group, adult=True) if p.hunger < 2]
        attack = len(party)
        defense = min(len(defenders), c.raid_party_size) + c.defense_effectiveness * self._group_defense.get(target_group, 0)
        probability = attack / (attack + defense) if attack else 0.
        loot = min(c.raid_loot_cap, sum(p.food for p in self.living(group=target_group)))
        risk = c.casualty_probability * (1 - .75 * probability) * len(party) * c.casualty_aversion
        return probability * loot - c.raid_cost - risk, probability, loot

    def _kill(self, person, cause):
        if not person.alive:
            return
        person.alive = False
        self.societies[person.society]['deaths'] += 1
        self.groups[person.group]['deaths'] += 1
        self.gene_events['deaths_' + str(person.gene)] += 1
        estate = person.food
        self.societies[person.society]['bank'] += estate
        person.food = 0
        self.conflict_metrics['combat_deaths'] += 1
        self.group_conflict[person.group]['casualties'] += 1
        self._event('death', pid=person.pid, society=person.society, group=person.group,
                    gene=person.gene, estate=estate, cause=cause)

    def _raid(self, source, target, party, net, probability):
        c, rng = self.config, self.conflict_rng
        if not self._pay(party, c.raid_cost, 'conflict_raid', 'raid'):
            self.conflict_metrics['raid_unaffordable'] += 1
            return False
        defenders = [p for p in self.living(group=target, adult=True) if p.hunger < 2]
        rng.shuffle(defenders)
        defenders = defenders[:c.raid_party_size]
        # Fighting, on both sides, displaces labor rather than adding a free action.
        self._displaced.update(p.pid for p in party + defenders)
        self._tick_raiders.add(source)
        self._tick_raided.add(target)
        self.conflict_metrics['raids'] += 1
        self.group_conflict[source]['raids'] += 1
        self.group_conflict[target]['times_raided'] += 1
        success = rng.random() < probability
        loot, victims, recipients = 0, [], []
        if success:
            residents = self.living(group=target)
            rng.shuffle(residents)
            remaining = c.raid_loot_cap
            for person in residents:
                amount = min(remaining, person.food)
                if amount:
                    person.food -= amount
                    remaining -= amount
                    loot += amount
                    victims.append(dict(pid=person.pid, food=amount))
                if not remaining:
                    break
            for index, person in enumerate(party):
                amount = loot // len(party) + int(index < loot % len(party))
                person.food += amount
                recipients.append(dict(pid=person.pid, food=amount))
            self.conflict_metrics['raid_successes'] += 1
            self.conflict_metrics['raid_loot'] += loot
            self.group_conflict[source]['raid_loot_in'] += loot
            self.group_conflict[target]['raid_loot_out'] += loot
        self._event('raid', source=source, target=target, party=[p.pid for p in party],
                    defenders=[p.pid for p in defenders], expected_net=net,
                    success_probability=probability, success=success, food=loot,
                    victims=victims, recipients=recipients)
        for person in party:
            self._observe(person.pid, False)
            if rng.random() < c.casualty_probability * (.25 if success else 1.):
                self._kill(person, 'raid_attacker')
        for person in defenders:
            if rng.random() < c.casualty_probability * (1. if success else .25):
                self._kill(person, 'raid_defender')
        return True

    def _raids(self):
        c, rng = self.config, self.conflict_rng
        groups = list(range(len(self.groups)))
        rng.shuffle(groups)
        for source in groups:
            si = self.groups[source]['society']
            rate = c.raid_probability if c.raid_probability_by_society is None else c.raid_probability_by_society[si]
            capable = [p for p in self.living(group=source, adult=True) if p.hunger < 2 and p.pid not in self._displaced]
            if not capable or rng.random() >= rate:
                continue
            self.conflict_metrics['raid_opportunities'] += 1
            rng.shuffle(capable)
            party = capable[:c.raid_party_size]
            if sum(max(0, p.food - 2) for p in party) < c.raid_cost:
                self.conflict_metrics['raid_unaffordable'] += 1
                continue
            targets = [i for i, group in enumerate(self.groups) if group['society'] != si and self.living(group=i)]
            candidates = []
            for target in targets:
                net, probability, loot = self.raid_expected_net(party, target)
                if net > 0:
                    residents = self.living(group=target)
                    similarity = sum(self.affinity(p.pid, q.pid) for p in party for q in residents) / (len(party) * len(residents))
                    weight = net * (1 + c.outgroup_hostility * (1 - similarity))
                    candidates.append((target, net, probability, weight))
            if not candidates:
                self.conflict_metrics['raid_peace_choices'] += 1
                self._event('peace', group=source, reason='nonpositive_material_return')
                continue
            target, net, probability, _ = self._weighted_choice(candidates, [x[3] for x in candidates])
            self._raid(source, target, party, net, probability)

    def _sync_identities(self):
        """Ancestry follows v0.4 parent tag, culture/organization copy separately."""
        rng = self.conflict_rng
        for person in self.people.values():
            if person.pid in self.identities:
                continue
            parents = [self.identities[pid] for pid in person.parents]
            self.identities[person.pid] = Identity(person.tag,
                rng.choice(parents).ideology if parents else rng.randrange(4),
                rng.choice(parents).organization if parents else rng.randrange(4))
            self._event('identity_birth', pid=person.pid, ancestry=person.tag,
                        ideology=self.identities[person.pid].ideology,
                        organization=self.identities[person.pid].organization)

    def _learn_identities(self):
        rng, c = self.conflict_rng, self.config
        # Snapshot peer states prevents order-dependent cascading cultural copying.
        previous = {pid: (x.ideology, x.organization) for pid, x in self.identities.items()}
        for person in self.living(adult=True):
            peers = [p for p in self.living(society=person.society, adult=True)
                     if (p.nutrition, p.food) > (person.nutrition, person.food)]
            if not peers:
                continue
            model = rng.choice(peers)
            for axis, index, rate, metric in (
                ('ideology', 0, c.ideology_learning, 'identity_changes'),
                ('organization', 1, c.organization_learning, 'organization_changes'),
            ):
                if rng.random() < rate:
                    old, new = getattr(self.identities[person.pid], axis), previous[model.pid][index]
                    if old != new:
                        setattr(self.identities[person.pid], axis, new)
                        self.conflict_metrics[metric] += 1
                        self._event('identity_change', pid=person.pid, axis=axis, old=old, new=new, model=model.pid)

    def _can_work(self, person):
        if not super()._can_work(person):
            return False
        allowed = person.pid not in self._displaced and person.pid not in self._harvest_excluded
        if allowed:
            self._worked_this_tick.add(person.pid)
        return allowed

    def step(self):
        c = self.config
        self._phase_tick = self.tick + 1
        self._worked_this_tick = set()
        self._displaced, self._harvest_excluded = set(), set()
        self._tick_raiders, self._tick_raided = set(), set()
        start_harvest = [g['harvest'] for g in self.groups]
        if c.conflict_enabled:
            self._prepare_defense()
            if c.interpersonal_enabled:
                self._interpersonal()
            if c.raids_enabled:
                self._raids()
            for person in self.living(adult=True):
                if person.pid in self._displaced:
                    self.conflict_metrics['conflict_work_displacement'] += 1
                    self.group_conflict[person.group]['work_displaced'] += 1
                elif self.conflict_rng.random() >= c.harvest_participation_by_society[person.society]:
                    self._harvest_excluded.add(person.pid)
                    self.conflict_metrics['harvest_intervention_displacement'] += 1
        # Existing governance, production, paid monitoring, meals, births, allele
        # accounting, inheritance, cultural selection, exit and adoption all run.
        super().step()
        self._recent_contribution = {p.pid: p.last_cooperated if p.pid in self._worked_this_tick else None
                                     for p in self.people.values()}
        self._sync_identities()
        if c.conflict_enabled:
            self._learn_identities()
        for group, stats in enumerate(self.group_conflict):
            stats['own_harvest'] = self.groups[group]['harvest']
            role = ('both' if group in self._tick_raiders and group in self._tick_raided else
                    'raider' if group in self._tick_raiders else
                    'target' if group in self._tick_raided else 'peaceful')
            prior = self._prior_roles.get(group)
            if role != 'peaceful' and prior is not None and prior != role:
                stats['role_switches'] += 1
            if role != 'peaceful':
                self._prior_roles[group] = role
            if c.trace:
                self.group_trajectories.append(dict(tick=self.tick, group=group, society=self.groups[group]['society'],
                    population=len(self.living(group=group)), biomass=self.groups[group]['biomass'],
                    private_food=sum(p.food for p in self.living(group=group)), role=role,
                    harvest=self.groups[group]['harvest'] - start_harvest[group], **{k: v for k, v in stats.items() if k != 'group'}))
        self.check()

    def check(self):
        super().check()
        # StressWorld invokes the virtual method while constructing base state.
        if not hasattr(self, 'identities'):
            return
        births = sum(s['births'] for s in self.societies)
        deaths = sum(s['deaths'] for s in self.societies)
        initial = sum(s['initial_population'] for s in self.societies)
        if initial + births - deaths != len(self.living()):
            raise RuntimeError('demographic event identity violated')
        for si, society in enumerate(self.societies):
            expected = society['initial_population'] + society['births'] - society['deaths'] + society['migration_in'] - society['migration_out']
            if expected != len(self.living(society=si)):
                raise RuntimeError('society demographic event identity violated')
        for pid, identity in self.identities.items():
            if identity.ancestry != self.people[pid].tag:
                raise RuntimeError('ancestry and inherited neutral tag mismatch')
            if any(type(getattr(identity, x)) is not int or not 0 <= getattr(identity, x) < 4
                   for x in ('ancestry', 'ideology', 'organization')):
                raise RuntimeError('invalid social identity')
            if not math.isfinite(identity.reputation) or not 0 <= identity.reputation <= 1:
                raise RuntimeError('invalid behavioral reputation')
        if any(p.food for p in self.people.values() if not p.alive):
            raise RuntimeError('dead person retains private food')

    def report(self):
        report = super().report()
        report.update(model='multilevel_conflict_ecology_v0.5',
            initial_identity_hash=self.initial_identity_hash,
            initial_identity_counts=self.initial_identity_counts,
            identities={pid: asdict(identity) for pid, identity in self.identities.items()},
            final_identity_counts=self._identity_counts(),
            recent_public_contribution=dict(self._recent_contribution),
            conflict_metrics=dict(self.conflict_metrics),
            group_conflict=[dict(x) for x in self.group_conflict],
            conflict_events=list(self.conflict_events),
            group_trajectories=list(self.group_trajectories))
        report['ledger']['balance'] = (report['ledger']['initial'] + report['ledger']['renewable_input'] -
                                       report['ledger']['remaining'] - sum(report['ledger']['outflows'].values()))
        report['limits'].extend([
            'Ancestry labels are arbitrary social markers, never empirical racial genetics or innate aggression',
            'Ideology and organization are mutable labels copied from better-fed peers; no semantic doctrines or formal organizations',
            'Conflict opportunities are stipulated; raid abstention/target choice uses myopic loot-minus-fees/casualty-risk margin, excluding forgone production and downstream losses: not optimal expected net welfare or equilibrium strategies',
            'Food-paid guard services last one tick; at most raid_party_size active fighters per side forgo that tick harvest; all paid group guards add defensive strength; no technology, geography or conquest',
            'Reputation is perfect public centralized observed aid/aggression history; separate costly noisy verification inspects last-tick public contribution evidence, which expires for nonworkers; neither reveals hidden intent',
            'Default badge_claims verification checks only claimed badges; optional all_recipients screening also excludes some unbadged dependents/nonworkers and is a separate intervention',
            'A contribution badge signals only a last-tick public-production cooperation attempt, not quantity delivered, nonviolence or universal prosocial behavior; biomass exhaustion may limit delivery; founders/nonworkers have unknown evidence, not observed defection',
            'Raid/theft opportunity probabilities are fixed experimental interventions, not evolving aggression genes; learned v0.4 culture governs aid/public production, and aggression depends on available resources/defenses',
            'Zero identity weights sets equal neutral affinity 0.5: removes identity differentiation but is not the same as removing all aid favoritism with ingroup_aid_bias=0',
            'The visible paid cooperation badge is spoofable and unlinked to the abstract inherited allele; this is a green-beard-like signaling hypothesis, not a genetic green-beard result',
            'Only adult combatants suffer direct combat casualties; stolen food may indirectly affect any resident; estates conserve food and ownership shares',
            'No fixed predator ethnicity; raid/target roles are actions, and forced harvest/raid profiles are explicit external interventions',
            'Conflict precedes inherited production/governance/maintenance each tick; newborns enter after fighting and first face conflict next tick',
            'No empirical calibration, arms market, treaties, foresight, strategic best response, persistent predator-prey cycle or whole-model ESS certificate',
        ])
        return report


def run(seed=0, config=ConflictConfig(), regimes=REGIMES, initial_override=None):
    world = ConflictWorld(seed, config, regimes, initial_override)
    for _ in range(config.horizon):
        world.step()
    return world.report()
