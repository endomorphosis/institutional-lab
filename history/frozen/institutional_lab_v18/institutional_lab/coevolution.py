"""Auditable abstract gene/culture competition layered on v0.6.

These binary research loci are not human genes, ethnic types, or estimated
heritabilities. Only an actor's own expressed preferences enter its decisions;
other actors observe behavior and, optionally, an expressly visible signal.
"""
from dataclasses import dataclass
import hashlib
import json
import math
from random import Random

from .multilevel import REGIMES, STRATEGIES
from .strategic import StrategicConfig, StrategicWorld

LOCI = ('ingroup_help', 'outgroup_hostility', 'verification', 'signal', 'signal_help')
ATTITUDES = LOCI[:3]


def _probability(value):
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value) and 0 <= value <= 1


def _hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


@dataclass(frozen=True)
class CoevolutionConfig(StrategicConfig):
    coevolution_enabled: bool = True
    trait_genetic_weight: float = .35
    trait_cultural_weight: float = .45
    trait_environment_weight: float = .2
    trait_mutation: float = .01
    attitude_learning: float = .1
    attitude_learning_rate: float = .25
    attitude_mutation: float = .02
    ideology_innovation: float = .01
    ideology_attitudes: tuple = ((.25, .25, .5), (.1, 0., .75), (.75, .1, .5), (.8, .9, .25))
    signal_linkage: str = 'disabled'
    signal_recombination: float = .5
    signal_help_strength: float = .5
    hostility_utility_scale: float = 2.

    def __post_init__(self):
        super().__post_init__()
        if type(self.coevolution_enabled) is not bool:
            raise ValueError('coevolution_enabled must be bool')
        for name in ('trait_genetic_weight', 'trait_cultural_weight', 'trait_environment_weight',
                     'trait_mutation', 'attitude_learning', 'attitude_learning_rate',
                     'attitude_mutation', 'ideology_innovation', 'signal_recombination',
                     'signal_help_strength'):
            if not _probability(getattr(self, name)):
                raise ValueError(name + ' must lie in [0,1]')
        if self.trait_genetic_weight + self.trait_cultural_weight + self.trait_environment_weight > 1 + 1e-12:
            raise ValueError('trait weights must sum to at most one; remainder is neutral')
        if self.signal_linkage not in ('disabled', 'tight', 'recombining'):
            raise ValueError('unknown signal_linkage')
        if self.signal_recombination > .5:
            raise ValueError('signal_recombination must lie in [0,.5]')
        if isinstance(self.hostility_utility_scale, bool) or not isinstance(self.hostility_utility_scale, (int, float)) or not math.isfinite(self.hostility_utility_scale) or self.hostility_utility_scale < 0:
            raise ValueError('hostility_utility_scale must be finite and nonnegative')
        if not isinstance(self.ideology_attitudes, tuple) or len(self.ideology_attitudes) != 4 or any(
                not isinstance(row, tuple) or len(row) != 3 or not all(_probability(x) for x in row)
                for row in self.ideology_attitudes):
            raise ValueError('ideology_attitudes must be a four by three probability tuple')


class CoevolutionWorld(StrategicWorld):
    def __init__(self, seed=0, config=CoevolutionConfig(), regimes=REGIMES,
                 initial_override=None, trait_override=None):
        if not isinstance(config, CoevolutionConfig):
            raise ValueError('CoevolutionWorld requires CoevolutionConfig')
        self._coevolution_ready = False
        self._coevolution_in_step = False
        super().__init__(seed, config, regimes, initial_override)
        # Neither stream shares a draw with genes/tags/regime choices in v0.6.
        self.trait_rng = Random((seed << 32) + 0xC0E701)
        self.attitude_rng = Random((seed << 32) + 0xC017A7)
        self.genomes = {pid: {locus: self.trait_rng.randrange(2) for locus in LOCI} for pid in self.people}
        self.attitudes = {pid: dict.fromkeys(ATTITUDES, .5) for pid in self.people}
        self._apply_initial_traits({} if trait_override is None else trait_override)
        self.initial_trait_hash = _hash(dict(genomes=self.genomes, attitudes=self.attitudes))
        self.initial_genomes = {pid: dict(g) for pid, g in self.genomes.items()}
        self.initial_attitudes = {pid: dict(g) for pid, g in self.attitudes.items()}
        self.initial_membership = {p.pid: dict(group=p.group, society=p.society, ideology=self.identities[p.pid].ideology) for p in self.people.values()}
        self.initial_trait_counts = self._trait_counts()
        self.trait_events = []
        self.trait_ledger = {locus: dict.fromkeys(('birth_inherited_0', 'birth_inherited_1',
            'mutation_0_to_1', 'mutation_1_to_0', 'deaths_0', 'deaths_1',
            'intervention_0_to_1', 'intervention_1_to_0'), 0) for locus in LOCI}
        self.coevolution_metrics = dict.fromkeys(('trait_births', 'trait_deaths', 'trait_mutations',
            'attitude_births', 'attitude_mutations', 'cultural_copies', 'ideology_innovations',
            'aid_choices', 'hostility_choices', 'verification_choices', 'signal_aid_choices',
            'genetic_expression_l1'), 0)
        self.selection_decomposition = []
        self.introductions = []
        self.introduction_trajectories = []
        self._genetic_markers = {}
        self._cultural_markers = {}
        self._recorded_deaths = set()
        self._visible_signals = {pid: genome['signal'] for pid, genome in self.genomes.items()}
        self._coevolution_ready = True
        self.check()

    @property
    def coevolution_active(self):
        return self.config.coevolution_enabled

    def _apply_initial_traits(self, override):
        if not isinstance(override, dict):
            raise ValueError('trait_override must be a dict')
        if override and set(override) <= set(LOCI):
            override = {'loci': override}
        if set(override) - {'loci', 'individuals', 'attitudes'} or any(not isinstance(value, dict) for value in override.values()):
            raise ValueError('unknown trait_override key')
        for locus, value in override.get('loci', {}).items():
            self._validate_allele(locus, value)
            for genome in self.genomes.values():
                genome[locus] = value
        for pid, loci in override.get('individuals', {}).items():
            if type(pid) is not int or pid not in self.people or not isinstance(loci, dict):
                raise ValueError('invalid founder override')
            for locus, value in loci.items():
                self._validate_allele(locus, value)
                self.genomes[pid][locus] = value
        for pid, attitude in override.get('attitudes', {}).items():
            if type(pid) is not int or pid not in self.people:
                raise ValueError('invalid attitude founder')
            self.attitudes[pid] = self._validate_attitudes(attitude)

    @staticmethod
    def _validate_allele(locus, value):
        if locus not in LOCI or type(value) is not int or value not in (0, 1):
            raise ValueError('locus must be declared and allele must be integer zero or one')

    @staticmethod
    def _validate_attitudes(attitudes):
        if isinstance(attitudes, (list, tuple)) and len(attitudes) == 3:
            attitudes = dict(zip(ATTITUDES, attitudes))
        if not isinstance(attitudes, dict) or set(attitudes) != set(ATTITUDES) or not all(_probability(v) for v in attitudes.values()):
            raise ValueError('attitudes must give three probabilities')
        return dict(attitudes)

    def _trait_counts(self):
        return {locus: {str(value): sum(self.genomes[p.pid][locus] == value for p in self.living())
                        for value in (0, 1)} for locus in LOCI}

    def environmental_cues(self, pid):
        """Public context only; capacity pressure is not a human biological claim."""
        person = self.people[pid]
        group = self.groups[person.group]
        members = self.living(group=person.group)
        return dict(ingroup_help=sum(p.food < 2 for p in members) / max(1, len(members)),
                    outgroup_hostility=1 - group['biomass'] / max(1, group['capacity']),
                    verification=1 - group['cooperation_history'])

    def phenotype_components(self, pid):
        """Researcher/actor-self diagnostic, never an observation of another genome."""
        c = self.config
        doctrine = c.ideology_attitudes[self.identities[pid].ideology]
        culture = {locus: (.5 * self.attitudes[pid][locus] + .5 * doctrine[i]
                   if c.ideology_preferences_enabled else self.attitudes[pid][locus])
                   for i, locus in enumerate(ATTITUDES)}
        return dict(genetic={locus: self.genomes[pid][locus] for locus in ATTITUDES},
                    cultural=culture, environment=self.environmental_cues(pid))

    def phenotype(self, pid):
        components = self.phenotype_components(pid)
        c = self.config
        return {locus: max(0., min(1., .5 + c.trait_genetic_weight * (components['genetic'][locus] - .5)
                    + c.trait_cultural_weight * (components['cultural'][locus] - .5)
                    + c.trait_environment_weight * (components['environment'][locus] - .5)))
                for locus in ATTITUDES}

    def observable_signal(self, pid):
        return bool(self.config.signal_linkage != 'disabled' and self._visible_signals[pid])

    def raid_utilities(self, party, forecast):
        scores = super().raid_utilities(party, forecast)
        if not self.coevolution_active or not self._coevolution_ready:
            return scores
        targets = self.living(group=forecast['target'])
        for pid in scores:
            dissimilarity = (sum(1 - self.affinity(pid, target.pid) for target in targets)
                             / len(targets) if targets else 0.)
            # Actor-self preference, never a genotype observation of targets.
            scores[pid] += (self.config.hostility_utility_scale
                            * self.phenotype(pid)['outgroup_hostility'] * dissimilarity)
        return scores

    def aid_probability(self, donor, recipient):
        identity = self.identities[recipient.pid]
        trust = max(identity.reputation, .8 if identity.badge else 0.)
        cultural = {'C': 1., 'F': trust, 'E': 1., 'D': .15}[donor.culture]
        help_bias = self.phenotype(donor.pid)['ingroup_help']
        favoritism = 1 - self.config.ingroup_aid_bias * help_bias * (1 - self.affinity(donor.pid, recipient.pid))
        probability = self.config.aid_probability * cultural * (.25 + .75 * favoritism)
        if self.config.signal_linkage != 'disabled' and self.observable_signal(recipient.pid):
            # Declared receptor/help locus; arbitrary social badges are NOT genes.
            response = self.config.trait_genetic_weight * self.genomes[donor.pid]['signal_help']
            probability += (1 - probability) * self.config.signal_help_strength * response
        return max(0., min(1., probability))

    def _aid(self, donor, recipient):
        if not self.coevolution_active:
            return super()._aid(donor, recipient)
        c = self.config
        self.coevolution_metrics['aid_choices'] += 1
        self.coevolution_metrics['signal_aid_choices'] += int(c.signal_linkage != 'disabled' and self.observable_signal(recipient.pid))
        probability = self.aid_probability(donor, recipient)
        if self.conflict_rng.random() >= probability or donor.food <= 2 or not self._verify(donor, recipient):
            return False
        amount = min(c.aid_amount, max(0, donor.food - 2), max(0, 4 - recipient.food))
        if not amount:
            return False
        donor.food -= amount
        recipient.food += amount
        identity = self.identities[recipient.pid]
        self.conflict_metrics['aid_transfers'] += 1
        self.conflict_metrics['aid_food'] += amount
        self.conflict_metrics['spoof_aid_food'] += amount if identity.spoofed else 0
        self.group_conflict[donor.group]['aid_out'] += amount
        self.group_conflict[recipient.group]['aid_in'] += amount
        self._observe(donor.pid, True)
        self._event('aid', donor=donor.pid, recipient=recipient.pid, food=amount,
                    affinity=self.affinity(donor.pid, recipient.pid), spoofed_recipient=identity.spoofed,
                    choice_probability=probability)
        return True

    def verification_probability(self, donor):
        return self.config.verification_probability * self.phenotype(donor.pid)['verification']

    def _verify(self, donor, recipient):
        if not self.coevolution_active:
            return super()._verify(donor, recipient)
        c, rng = self.config, self.conflict_rng
        if c.verification_scope == 'badge_claims' and not self.identities[recipient.pid].badge:
            self.conflict_metrics['verification_skipped_unbadged'] += 1
            return True
        self.coevolution_metrics['verification_choices'] += 1
        if rng.random() >= self.verification_probability(donor):
            return True
        if not self._pay([donor], c.verification_cost, 'conflict_verification', 'verification'):
            return True
        evidence = self._recent_contribution.get(recipient.pid)
        genuine = evidence is True
        accepted = genuine if rng.random() < c.verification_accuracy else not genuine
        for metric, value in dict(verification_checks=1, verification_rejections=int(not accepted),
            verification_false_positives=int(genuine and not accepted),
            verification_false_negatives=int(evidence is False and accepted),
            verification_unknown_checks=int(evidence is None),
            verification_unknown_accepts=int(evidence is None and accepted),
            verification_unknown_rejections=int(evidence is None and not accepted)).items():
            self.conflict_metrics[metric] += value
        self._event('verification', donor=donor.pid, recipient=recipient.pid, genuine=genuine,
                    accepted=accepted, contribution_evidence=evidence)
        return accepted

    def theft_expected_net(self, actor, target):
        material, probability, loot = super().theft_expected_net(actor, target)
        if not self.coevolution_active or not self._coevolution_ready:
            return material, probability, loot
        preference = self.config.hostility_utility_scale * self.phenotype(actor.pid)['outgroup_hostility'] * (1 - self.affinity(actor.pid, target.pid))
        return material + preference, probability, loot

    def _interpersonal(self):
        if not self.coevolution_active:
            return super()._interpersonal()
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
            needy = [p for p in peers if p.food < 4]
            if needy:
                target = self._weighted_choice(needy, [1 + self.identities[p.pid].reputation + int(self.identities[p.pid].badge) for p in needy])
                if self._aid(actor, target):
                    continue
            hostility = self.phenotype(actor.pid)['outgroup_hostility']
            rate = c.theft_probability if c.theft_probability_by_society is None else c.theft_probability_by_society[actor.society]
            self.coevolution_metrics['hostility_choices'] += 1
            if rng.random() >= min(1., rate * (.5 + hostility)):
                continue
            targets = [p for p in peers if p.food > 0]
            if targets:
                target = self._weighted_choice(targets, [p.food * (1 + (c.outgroup_hostility + hostility) *
                    (1 - self.affinity(actor.pid, p.pid))) for p in targets])
                self._theft(actor, target)

    def _inherit_traits(self, person):
        a, b = person.parents
        rng, c = self.trait_rng, self.config
        sources = {locus: rng.choice((a, b)) for locus in ATTITUDES}
        sources['signal'] = rng.choice((a, b))
        # Always consume the same draw in all modes, preserving neutral controls.
        recombine = rng.random() < c.signal_recombination
        sources['signal_help'] = ((b if sources['signal'] == a else a)
                                  if c.signal_linkage != 'tight' and recombine else sources['signal'])
        inherited = {locus: self.genomes[sources[locus]][locus] for locus in LOCI}
        genome = dict(inherited)
        mutations = []
        for locus in LOCI:
            self.trait_ledger[locus]['birth_inherited_' + str(genome[locus])] += 1
            if rng.random() < c.trait_mutation:
                old = genome[locus]
                genome[locus] = 1 - old
                self.trait_ledger[locus][f'mutation_{old}_to_{1-old}'] += 1
                mutations.append(locus)
        self.genomes[person.pid] = genome
        self._visible_signals[person.pid] = genome['signal']
        for label, marker in self._genetic_markers.items():
            marker['values'][person.pid] = marker['values'].get(sources[marker['locus']], 0)
        cultural_parent = self.attitude_rng.choice((a, b))
        self.attitudes[person.pid] = dict(self.attitudes[cultural_parent])
        for marker in self._cultural_markers.values():
            marker[person.pid] = marker.get(cultural_parent, 0.)
        attitude_mutations = []
        for locus in ATTITUDES:
            if self.attitude_rng.random() < c.attitude_mutation:
                before = self.attitudes[person.pid][locus]
                self.attitudes[person.pid][locus] = max(0., min(1., before + self.attitude_rng.uniform(-.1, .1)))
                attitude_mutations.append(locus)
        self.trait_events.append(dict(tick=self.tick, event='trait_birth', pid=person.pid,
            parents=list(person.parents), sources=sources, inherited=inherited, genome=dict(genome),
            mutations=mutations, cultural_parent=cultural_parent, attitudes=dict(self.attitudes[person.pid]),
            attitude_mutations=attitude_mutations))
        self.coevolution_metrics['trait_births'] += 1
        self.coevolution_metrics['trait_mutations'] += len(mutations)
        self.coevolution_metrics['attitude_births'] += 1
        self.coevolution_metrics['attitude_mutations'] += len(attitude_mutations)

    def _sync_traits(self):
        if not self._coevolution_ready or not self.coevolution_active:
            return
        for person in self.people.values():
            if person.pid not in self.genomes:
                self._inherit_traits(person)
            if not person.alive and person.pid not in self._recorded_deaths:
                self._recorded_deaths.add(person.pid)
                for locus, allele in self.genomes[person.pid].items():
                    self.trait_ledger[locus]['deaths_' + str(allele)] += 1
                self.coevolution_metrics['trait_deaths'] += 1
                self.trait_events.append(dict(tick=max(self.tick, self._phase_tick), event='trait_death', pid=person.pid,
                    genome=dict(self.genomes[person.pid]), group=person.group, society=person.society))

    def _kill(self, person, cause):
        super()._kill(person, cause)
        self._sync_traits()

    def _sync_identities(self):
        super()._sync_identities()
        self._sync_traits()

    def _learn_attitudes(self):
        c, rng = self.config, self.attitude_rng
        previous = {pid: dict(value) for pid, value in self.attitudes.items()}
        old_markers = {label: dict(values) for label, values in self._cultural_markers.items()}
        for person in self.living(adult=True):
            peers = [p for p in self.living(society=person.society, adult=True)
                     if (p.nutrition, p.food) > (person.nutrition, person.food)]
            # Opportunity draw is made even when no better peer exists.
            if rng.random() < c.attitude_learning and peers:
                model = rng.choice(peers)
                rate = c.attitude_learning_rate
                before = dict(self.attitudes[person.pid])
                self.attitudes[person.pid] = {locus: (1 - rate) * previous[person.pid][locus] + rate * previous[model.pid][locus] for locus in ATTITUDES}
                for label, marker in self._cultural_markers.items():
                    marker[person.pid] = (1 - rate) * old_markers[label].get(person.pid, 0.) + rate * old_markers[label].get(model.pid, 0.)
                self.coevolution_metrics['cultural_copies'] += 1
                self.trait_events.append(dict(tick=self.tick, event='attitude_copy', pid=person.pid,
                    model=model.pid, rate=rate, before=before, after=dict(self.attitudes[person.pid])))
            if rng.random() < c.ideology_innovation:
                identity = self.identities[person.pid]
                old = identity.ideology
                identity.ideology = rng.choice(tuple(x for x in range(4) if x != old))
                self.coevolution_metrics['ideology_innovations'] += 1
                self.trait_events.append(dict(tick=self.tick, event='ideology_innovation', pid=person.pid,
                    old=old, new=identity.ideology))

    def _introduction(self, pid, label, channel):
        if not self.coevolution_active or self._coevolution_in_step:
            raise ValueError('introductions require enabled world between ticks')
        if type(pid) is not int or pid not in self.people or not self.people[pid].alive:
            raise ValueError('introduction requires a living person')
        if not isinstance(label, str) or not label or any(x['label'] == label for x in self.introductions):
            raise ValueError('introduction label must be nonempty and unique')
        p = self.people[pid]
        return dict(tick=self.tick, label=label, pid=pid, channel=channel,
                    group=p.group, society=p.society, age=p.age, food=p.food,
                    offspring=p.offspring, matured_offspring=p.matured_offspring,
                    genome_before=dict(self.genomes[pid]), attitudes_before=dict(self.attitudes[pid]),
                    ideology_before=self.identities[pid].ideology, strategy_before=p.culture)

    def introduce_trait(self, pid, locus, value, label='rare'):
        self._validate_allele(locus, value)
        event = self._introduction(pid, label, 'genetic')
        old = self.genomes[pid][locus]
        if old != value:
            self.trait_ledger[locus][f'intervention_{old}_to_{value}'] += 1
        self.genomes[pid][locus] = value
        self._visible_signals[pid] = self.genomes[pid]['signal']
        self._genetic_markers[label] = dict(locus=locus, values={pid: 1})
        event.update(locus=locus, old=old, new=value, neutral=old == value)
        self.introductions.append(event)
        self.trait_events.append(dict(event='trait_intervention', **event))
        self._record_introductions()
        self.check()
        return dict(event)

    def introduce_culture(self, pid, ideology=None, attitudes=None, strategy=None, label='rare'):
        if ideology is not None and (type(ideology) is not int or ideology not in range(4)):
            raise ValueError('ideology must be integer in range(4)')
        if strategy is not None and strategy not in STRATEGIES:
            raise ValueError('unknown cultural strategy')
        values = self._validate_attitudes(attitudes) if attitudes is not None else None
        event = self._introduction(pid, label, 'cultural')
        if ideology is not None:
            self.identities[pid].ideology = ideology
        if values is not None:
            self.attitudes[pid] = values
        if strategy is not None:
            self.people[pid].culture = strategy
        self._cultural_markers[label] = {pid: 1.}
        event.update(ideology=self.identities[pid].ideology, attitudes=dict(self.attitudes[pid]),
            strategy=self.people[pid].culture,
            neutral=(event['ideology_before'] == self.identities[pid].ideology and
                     event['attitudes_before'] == self.attitudes[pid] and event['strategy_before'] == self.people[pid].culture))
        self.introductions.append(event)
        self.trait_events.append(dict(event='culture_intervention', **event))
        self._record_introductions()
        self.check()
        return dict(event)

    def _introduction_outcomes(self):
        result = []
        for intro in self.introductions:
            label, focal = intro['label'], intro['pid']
            marker = self._genetic_markers[label]['values'] if intro['channel'] == 'genetic' else self._cultural_markers[label]
            living = self.living()
            focal_group = self.living(group=intro['group'])
            focal_mass = sum(marker.get(p.pid, 0) for p in focal_group)
            result.append(dict(label=label, channel=intro['channel'], tick=self.tick,
                origin_alive=self.people[focal].alive, origin_offspring=self.people[focal].offspring - intro['offspring'],
                origin_matured_offspring=self.people[focal].matured_offspring - intro['matured_offspring'],
                marker_mass=sum(marker.get(p.pid, 0) for p in living),
                marker_frequency=sum(marker.get(p.pid, 0) for p in living) / len(living) if living else None,
                population=len(living), focal_group=intro['group'],
                focal_group_population=len(focal_group), focal_group_marker_mass=focal_mass,
                focal_group_marker_frequency=focal_mass / len(focal_group) if focal_group else None,
                by_group=[dict(group=group, population=len(self.living(group=group)),
                    marker_mass=sum(marker.get(p.pid, 0) for p in self.living(group=group))) for group in range(len(self.groups))],
                marked_individuals=sum(marker.get(p.pid, 0) > 0 for p in living),
                focal_allele_count=(sum(self.genomes[p.pid][intro['locus']] == intro['new'] for p in living)
                                    if intro['channel'] == 'genetic' else None)))
        return result

    def _record_introductions(self):
        current = self._introduction_outcomes()
        # Multiple introductions at one time replace that time's snapshot.
        self.introduction_trajectories = [row for row in self.introduction_trajectories if row['tick'] != self.tick]
        self.introduction_trajectories.extend(current)

    def _selection(self, before, birth_start):
        n = len(before)
        living = self.living()
        n_after = len(living)
        births = [p for p in self.people.values() if p.pid >= birth_start]
        weights = {pid: float(self.people[pid].alive) for pid in before}
        for child in births:
            for parent in child.parents:
                weights[parent] += .5
        inherited = {event['pid']: event['inherited'] for event in self.trait_events
                     if event['event'] == 'trait_birth' and event['pid'] >= birth_start}
        survival_fraction = sum(self.people[pid].alive for pid in before) / n if n else 0.
        if abs(sum(weights.values()) - n_after) > 1e-10:
            raise RuntimeError('parental fitness weights do not match end population')
        for locus in LOCI:
            if not n or not n_after:
                self.selection_decomposition.append(dict(tick=self.tick, locus=locus,
                    initial_population=n, final_population=n_after, before_mean=None if not n else sum(v['genome'][locus] for v in before.values()) / n,
                    after_mean=None if not n_after else sum(self.genomes[p.pid][locus] for p in living) / n_after,
                    selection=None, within=None, between=None, transmission=None, residual=None,
                    undefined_reason='empty_start' if not n else 'extinction'))
                continue
            mean = sum(v['genome'][locus] for v in before.values()) / n
            mean_w = n_after / n
            covariance = sum((weights[pid] - mean_w) * (v['genome'][locus] - mean) for pid, v in before.items()) / n
            within, between = 0., 0.
            for group in sorted({v['group'] for v in before.values()}):
                ids = [pid for pid, value in before.items() if value['group'] == group]
                group_z = sum(before[pid]['genome'][locus] for pid in ids) / len(ids)
                group_w = sum(weights[pid] for pid in ids) / len(ids)
                within += sum((weights[pid] - group_w) * (before[pid]['genome'][locus] - group_z) for pid in ids) / n
                between += len(ids) / n * (group_w - mean_w) * (group_z - mean)
            after = sum(self.genomes[p.pid][locus] for p in living) / n_after
            sampling_delta = sum(sum(self.genomes[parent][locus] for parent in child.parents) * -.5
                + inherited[child.pid][locus] for child in births)
            mutation_delta = sum(self.genomes[child.pid][locus] - inherited[child.pid][locus]
                for child in births)
            transmission = (sampling_delta + mutation_delta) / n_after
            survival_component = sum((float(self.people[pid].alive) - survival_fraction)
                * (v['genome'][locus] - mean) for pid, v in before.items()) / n_after
            selection = covariance / mean_w
            self.selection_decomposition.append(dict(tick=self.tick, locus=locus,
                initial_population=n, final_population=n_after, before_mean=mean, after_mean=after,
                mean_fitness=mean_w, selection=selection, within=within / mean_w,
                between=between / mean_w, transmission=transmission,
                sampling_transmission=sampling_delta / n_after, mutation_transmission=mutation_delta / n_after,
                survival_selection=survival_component, reproduction_selection=selection - survival_component,
                residual=after - mean - selection - transmission, undefined_reason=None))

    def step(self):
        if not self.coevolution_active:
            return super().step()
        before = {p.pid: dict(group=p.group, genome=dict(self.genomes[p.pid])) for p in self.living()}
        birth_start = self.next_id
        self._coevolution_in_step = True
        try:
            super().step()
            self._sync_traits()
            self._learn_attitudes()
            self._selection(before, birth_start)
            self.coevolution_metrics['genetic_expression_l1'] += sum(
                abs(self.config.trait_genetic_weight * (self.genomes[p.pid][locus] - .5))
                for p in self.living() for locus in ATTITUDES)
            self._record_introductions()
        finally:
            self._coevolution_in_step = False
        self.check()

    def check(self):
        super().check()
        if not self._coevolution_ready or not self.coevolution_active or self._coevolution_in_step:
            return
        if set(self.genomes) != set(self.people) or set(self.attitudes) != set(self.people):
            raise RuntimeError('missing trait record')
        for pid, genome in self.genomes.items():
            if set(genome) != set(LOCI) or any(type(value) is not int or value not in (0, 1) for value in genome.values()):
                raise RuntimeError('invalid genome')
            if set(self.attitudes[pid]) != set(ATTITUDES) or not all(_probability(v) for v in self.attitudes[pid].values()):
                raise RuntimeError('invalid learned attitude')
            if self._visible_signals[pid] != genome['signal']:
                raise RuntimeError('signal expression out of sync')
        counts = self._trait_counts()
        for locus in LOCI:
            e = self.trait_ledger[locus]
            for allele in (0, 1):
                other = 1 - allele
                expected = (self.initial_trait_counts[locus][str(allele)] + e[f'birth_inherited_{allele}']
                    + e[f'mutation_{other}_to_{allele}'] - e[f'mutation_{allele}_to_{other}']
                    - e[f'deaths_{allele}'] + e[f'intervention_{other}_to_{allele}'] - e[f'intervention_{allele}_to_{other}'])
                if counts[locus][str(allele)] != expected:
                    raise RuntimeError('trait allele event identity violated: ' + locus)
        if self.coevolution_metrics['trait_births'] != sum(s['births'] for s in self.societies):
            raise RuntimeError('trait birth count mismatch')
        if self.coevolution_metrics['trait_deaths'] != sum(s['deaths'] for s in self.societies):
            raise RuntimeError('trait death count mismatch')
        for marker in self._cultural_markers.values():
            if not all(_probability(value) for value in marker.values()):
                raise RuntimeError('invalid cultural influence mass')
        for row in self.selection_decomposition[-len(LOCI):]:
            if row['residual'] is not None and (abs(row['residual']) > 1e-10 or abs(row['selection'] - row['within'] - row['between']) > 1e-10):
                raise RuntimeError('selection decomposition identity violated')

    def _lineage_success(self):
        # Pedigree shares are explicitly NOT the linked-locus origin markers.
        ancestry = {}
        for pid, person in self.people.items():
            if not person.parents:
                ancestry[pid] = {pid: 1.}
            else:
                ancestry[pid] = {}
                for parent in person.parents:
                    for founder, share in ancestry[parent].items():
                        ancestry[pid][founder] = ancestry[pid].get(founder, 0.) + .5 * share
        return [dict(pid=pid, initial_group=self.initial_membership[pid]['group'],
                     initial_society=self.initial_membership[pid]['society'],
                     initial_ideology=self.initial_membership[pid]['ideology'],
                     alive=self.people[pid].alive, food=self.people[pid].food,
                     offspring=self.people[pid].offspring, matured_offspring=self.people[pid].matured_offspring,
                     descendant_share=sum(ancestry[p.pid].get(pid, 0.) for p in self.living() if p.pid != pid))
                for pid in self.initial_genomes]

    def report(self):
        report = super().report()
        report.update(model='gene_culture_competition_v0.7', coevolution_active=self.coevolution_active,
            loci=list(LOCI), initial_trait_hash=self.initial_trait_hash,
            initial_genomes=self.initial_genomes, initial_attitudes=self.initial_attitudes,
            initial_trait_counts=self.initial_trait_counts,
            genomes={pid: dict(g) for pid, g in self.genomes.items()},
            attitudes={pid: dict(g) for pid, g in self.attitudes.items()},
            trait_counts=self._trait_counts() if self.coevolution_active else self.initial_trait_counts,
            trait_ledger={locus: dict(e) for locus, e in self.trait_ledger.items()},
            trait_events=list(self.trait_events), coevolution_metrics=dict(self.coevolution_metrics),
            selection_decomposition=list(self.selection_decomposition),
            lineage_success=self._lineage_success() if self.coevolution_active else [],
            introductions=list(self.introductions), introduction_outcomes=self._introduction_outcomes(),
            introduction_trajectories=list(self.introduction_trajectories))
        report['limits'].extend([
            'v0.7 loci are abstract haploid binary research variables, not human genes, race/ethnicity categories, heritability estimates, or innate group rankings',
            'Separate founder RNG creates genes independently of ancestry labels and institutions; finite-sample accidental correlation is possible; inherited mating remains local and resource funded',
            'Phenotype weights, ideological doctrines, imitation and context effects are stipulated hypotheses, not empirical estimates; public-production gene/cultural policy remains inherited v0.6',
            'Signal/linkage module is disabled by default and, when enabled, concerns a declared synthetic signal and aid response only, not ethnic identities or spoofable contribution badges',
            'New hostility changes utility as well as action probability; inherited theft expected_net now includes a declared nonmaterial preference and is not a physical food-return measure',
            'Selection decomposition uses survival plus one-half newborn parenthood over overlapping generations and fixed start-of-tick group membership; between-group covariance is descriptive, not proof of group adaptation or group reproduction',
            'Price transmission includes realized parental sampling/recombination and mutation; covariance plus transmission equals change, not a causal identification of evolutionary forces',
            'Cultural markers track fractional copying influence of learned attitude profiles, including subsequently innovated profiles; they do not label immutable ideologies or genetically inherited minds',
            'Genetic origin markers follow the sampled parent at the focal locus; pedigree descendant shares are reported separately and cannot substitute for marker or allele frequency',
            'Food, survival, births, offspring maturation, cultural spread and biological descent are different outcomes; finite-horizon persistence or rare-trait success is not an ESS certificate or a verdict about real governments',
        ])
        return report


def run(seed=0, config=CoevolutionConfig(), regimes=REGIMES, initial_override=None, trait_override=None):
    world = CoevolutionWorld(seed, config, regimes, initial_override, trait_override)
    for _ in range(config.horizon):
        world.step()
    return world.report()
