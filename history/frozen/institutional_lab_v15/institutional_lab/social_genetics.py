"""Hypothetical inherited social reaction norms, additive to v0.8.

These synthetic binary loci are not identified human genes, clinical diagnoses,
ancestral populations, or estimates of human heritability. Actors observe public
cues and recorded losses, never another actor's hidden behavioral alleles.
"""
from dataclasses import dataclass
import hashlib
import json
import math
from random import Random

from .multilevel import REGIMES
from .resistance import ResistanceConfig, ResistanceWorld

SOCIAL_LOCI = ('marker', 'recognition', 'help', 'exploitation', 'resistance')
SOCIAL_BUNDLE = SOCIAL_LOCI[:3]
MAX_SOCIAL_SCALE = 1_000_000  # Numerical safety bound, not an estimated parameter.
_LEDGER_KEYS = ('birth_inherited_0', 'birth_inherited_1', 'mutation_0_to_1',
    'mutation_1_to_0', 'deaths_0', 'deaths_1', 'intervention_0_to_1', 'intervention_1_to_0')
SOCIAL_METRICS = ('births', 'deaths', 'mutations', 'individual_aid_choices',
    'individual_aid_food', 'individual_exploitation_choices', 'individual_stolen_food',
    'individual_defense_choices', 'individual_defense_purchases', 'individual_defense_food',
    'state_proposals', 'state_authorized', 'state_help_food', 'state_extraction_food',
    'state_administration_food', 'resistance_choices', 'resistance_marginal_utility')


def _unit(value):
    return (not isinstance(value, bool) and isinstance(value, (int, float))
            and math.isfinite(value) and 0 <= value <= 1)


def _hash(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


@dataclass(frozen=True)
class SocialGeneticsConfig(ResistanceConfig):
    social_genetics_enabled: bool = True
    social_expression: str = 'both'
    social_assortment: str = 'marker'
    social_linkage: str = 'linked'
    social_recombination: float = .02
    social_recognition_error: float = .05
    social_mutation: float = .01
    social_genetic_weight: float = 1.
    social_help_strength: float = .5
    social_exploitation_strength: float = 2.
    social_resistance_strength: float = 8.
    social_state_transfer: int = 2
    social_state_cost: int = 1
    social_defense_cost: int = 1
    social_defense_units: int = 1

    def __post_init__(self):
        super().__post_init__()
        if type(self.social_genetics_enabled) is not bool:
            raise ValueError('social_genetics_enabled must be bool')
        for name, choices in (
            ('social_expression', ('off', 'individual', 'state', 'both')),
            ('social_assortment', ('marker', 'kin', 'tag')),
            ('social_linkage', ('linked', 'unlinked')),
        ):
            if getattr(self, name) not in choices:
                raise ValueError('unknown ' + name)
        for name in ('social_recombination', 'social_recognition_error',
                     'social_mutation', 'social_genetic_weight', 'social_help_strength'):
            if not _unit(getattr(self, name)):
                raise ValueError(name + ' must lie in [0,1]')
        if self.social_recombination > .5:
            raise ValueError('social_recombination must lie in [0,.5]')
        for name in ('social_exploitation_strength', 'social_resistance_strength'):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not 0 <= value <= MAX_SOCIAL_SCALE:
                raise ValueError(name + ' must be finite and lie in [0,1000000]')
        for name in ('social_state_transfer', 'social_state_cost', 'social_defense_cost', 'social_defense_units'):
            if type(getattr(self, name)) is not int or not 1 <= getattr(self, name) <= MAX_SOCIAL_SCALE:
                raise ValueError(name + ' must be an integer in [1,1000000]')


class SocialGeneticsWorld(ResistanceWorld):
    def __init__(self, seed=0, config=SocialGeneticsConfig(), regimes=REGIMES,
                 initial_override=None, trait_override=None, social_trait_override=None):
        if not isinstance(config, SocialGeneticsConfig):
            raise ValueError('SocialGeneticsWorld requires SocialGeneticsConfig')
        self._social_ready = False
        self._social_in_step = False
        super().__init__(seed, config, regimes, initial_override, trait_override)
        self.social_trait_rng = Random((seed << 32) + 0x509E71C)
        self.social_genomes = {pid: {locus: self.social_trait_rng.randrange(2)
                                    for locus in SOCIAL_LOCI} for pid in self.people}
        self._apply_social_override({} if social_trait_override is None else social_trait_override)
        self._social_visible_markers = {pid: g['marker'] for pid, g in self.social_genomes.items()}
        self._social_genome_records = {pid: dict(g) for pid, g in self.social_genomes.items()}
        self.initial_social_genomes = {pid: dict(g) for pid, g in self.social_genomes.items()}
        self.initial_social_trait_hash = _hash(self.initial_social_genomes)
        self.initial_social_trait_counts = self._social_trait_counts()
        self.social_trait_ledger = {locus: dict.fromkeys(_LEDGER_KEYS, 0) for locus in SOCIAL_LOCI}
        self.social_trait_events = []
        self.social_events = []
        self.social_metrics = dict.fromkeys(SOCIAL_METRICS, 0)
        self.social_selection_decomposition = []
        self.social_trajectories = []
        self.social_introductions = []
        self.social_introduction_trajectories = []
        self._social_origin_markers = {}
        self._social_deaths = set()
        self._social_personal_losses = dict.fromkeys(self.people, 0)
        self._social_current_losses = dict.fromkeys(self.people, 0)
        self._social_ready = True
        self.check()

    @property
    def social_active(self):
        return self.config.social_genetics_enabled

    def social_channel_active(self, channel):
        if channel not in ('individual', 'state'):
            raise ValueError('channel must be individual or state')
        return (self._social_ready and self.social_active and self.config.social_genetic_weight > 0
                and self.config.social_expression in (channel, 'both'))

    def _apply_social_override(self, override):
        if not isinstance(override, dict):
            raise ValueError('social_trait_override must be a dict')
        if override and set(override) <= set(SOCIAL_LOCI):
            override = {'loci': override}
        if set(override) - {'loci', 'individuals'} or any(not isinstance(x, dict) for x in override.values()):
            raise ValueError('unknown social_trait_override key')
        for locus, value in override.get('loci', {}).items():
            self._validate_social_allele(locus, value)
            for genome in self.social_genomes.values():
                genome[locus] = value
        for pid, genome in override.get('individuals', {}).items():
            if type(pid) is not int or pid not in self.people or not isinstance(genome, dict):
                raise ValueError('invalid social founder override')
            for locus, value in genome.items():
                self._validate_social_allele(locus, value)
                self.social_genomes[pid][locus] = value

    @staticmethod
    def _validate_social_allele(locus, value):
        if locus not in SOCIAL_LOCI or type(value) is not int or value not in (0, 1):
            raise ValueError('social locus must be declared and allele integer zero or one')

    def _social_event(self, event, **values):
        self.social_events.append(dict(tick=max(self.tick, self._phase_tick)
            if self._social_in_step else self.tick, event=event, **values))

    def _social_trait_counts(self):
        return {locus: {str(allele): sum(self.social_genomes[p.pid][locus] == allele
                    for p in self.living()) for allele in (0, 1)} for locus in SOCIAL_LOCI}

    def observable_social_marker(self, pid):
        """Displayed phenotype cache, not a target-genome lookup."""
        return self._social_visible_markers[pid]

    def social_match(self, actor, target):
        """Public cue match; genealogy, ancestry labels and markers are distinct."""
        if self.config.social_assortment == 'marker':
            return self.observable_social_marker(actor) == self.observable_social_marker(target)
        if self.config.social_assortment == 'tag':
            return self.people[actor].tag == self.people[target].tag
        a, b = self.people[actor], self.people[target]
        # Recognized close pedigree relations, not ethnic kinship or locus identity.
        return actor == target or actor in b.parents or target in a.parents or bool(set(a.parents) & set(b.parents))

    def recognized_social_match(self, actor, target):
        """One reproducible noisy public observation per directed dyad per tick.

        A keyed draw avoids forecast/diagnostic calls changing random streams.
        Recognition capacity is an actor-self gate applied by the decision, not
        evidence about a target's helping allele. At error .5 the cue is noise.
        """
        key = f'{self.seed}:{max(self.tick, self._phase_tick)}:{actor}:{target}:social-cue'
        draw = int.from_bytes(hashlib.sha256(key.encode()).digest()[:8], 'big') / 2**64
        return bool(self.social_match(actor, target)) != (draw < self.config.social_recognition_error)

    def social_phenotype(self, pid):
        """Actor-self/researcher diagnostic, never another actor's observation."""
        weight = self.config.social_genetic_weight if self.social_active and self.config.social_expression != 'off' else 0.
        return {locus: weight * self.social_genomes[pid][locus]
                for locus in ('help', 'exploitation', 'resistance')}

    def _recognizes(self, pid):
        return self.social_genomes[pid]['recognition']

    def aid_probability(self, donor, recipient):
        if self.coevolution_active:
            base = super().aid_probability(donor, recipient)
        else:
            identity = self.identities[recipient.pid]
            trust = max(identity.reputation, .8 if identity.badge else 0.)
            culture = {'C': 1., 'F': trust, 'E': 1., 'D': .15}[donor.culture]
            favoritism = 1 - self.config.ingroup_aid_bias * (1 - self.affinity(donor.pid, recipient.pid))
            base = self.config.aid_probability * culture * (.25 + .75 * favoritism)
        if not self.social_channel_active('individual'):
            return base
        gate = (self.social_phenotype(donor.pid)['help'] * self._recognizes(donor.pid)
                * self.config.social_help_strength * self.recognized_social_match(donor.pid, recipient.pid))
        return base + (1 - base) * gate

    def _aid(self, donor, recipient):
        if not self.social_channel_active('individual'):
            return super()._aid(donor, recipient)
        c = self.config
        probability = self.aid_probability(donor, recipient)
        self.social_metrics['individual_aid_choices'] += 1
        if self.coevolution_active:
            self.coevolution_metrics['aid_choices'] += 1
            self.coevolution_metrics['signal_aid_choices'] += int(c.signal_linkage != 'disabled' and self.observable_signal(recipient.pid))
        amount = 0
        if self.conflict_rng.random() < probability and donor.food > 2 and self._verify(donor, recipient):
            amount = min(c.aid_amount, max(0, donor.food - 2), max(0, 4 - recipient.food))
            if amount:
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
        self.social_metrics['individual_aid_food'] += amount
        self._social_event('individual_aid', actor=donor.pid, target=recipient.pid,
            recognized_match=self.recognized_social_match(donor.pid, recipient.pid),
            probability=probability, food=amount)
        return bool(amount)

    def theft_expected_net(self, actor, target):
        net, probability, loot = super().theft_expected_net(actor, target)
        if self.social_channel_active('individual'):
            net += (self.config.social_exploitation_strength * self.social_phenotype(actor.pid)['exploitation']
                    * self._recognizes(actor.pid) * (not self.recognized_social_match(actor.pid, target.pid)))
        return net, probability, loot

    def _theft(self, actor, target):
        before = self.conflict_metrics['stolen_food']
        result = super()._theft(actor, target)
        if self.social_active and self._social_ready:
            amount = self.conflict_metrics['stolen_food'] - before
            self._social_current_losses[target.pid] = self._social_current_losses.get(target.pid, 0) + amount
            if self.social_channel_active('individual'):
                self.social_metrics['individual_exploitation_choices'] += 1
                self.social_metrics['individual_stolen_food'] += amount
                self._social_event('individual_exploitation', actor=actor.pid, target=target.pid,
                    recognized_match=self.recognized_social_match(actor.pid, target.pid),
                    attempted=bool(result), food=amount)
        return result

    def social_observed_burden(self, pid, channel='state', peers=None):
        """Own loss plus public losses of recognized close interaction partners.

        Individual losses are previous-tick reported theft within a work group;
        state losses are current recorded payments/relief/repression discussed by
        actual political contacts. No hidden preference or genotype is observed.
        """
        if channel not in ('individual', 'state'):
            raise ValueError('channel must be individual or state')
        if channel == 'individual':
            loss = lambda other: self._social_personal_losses.get(other, 0)
            contacts = [p.pid for p in self.living(group=self.people[pid].group) if p.pid != pid]
        else:
            def loss(other):
                state = self.political_states[other]
                return max(0, state['last_burden'] - state['last_relief']) + state['last_repression']
            contacts = self.political_contacts.get(pid, []) if peers is None else list(peers)
        matches = [other for other in contacts if self.people[other].alive
                   and self.recognized_social_match(pid, other)] if self._recognizes(pid) else []
        own = loss(pid)
        matching = sum(loss(other) for other in matches) / len(matches) if matches else 0.
        return dict(own=own, matching_mean=matching, signal=min(1., (own + matching) / 2),
                    observed_peers=list(contacts), matching_peers=matches)

    def individual_resistance_incentive(self, pid):
        person, c = self.people[pid], self.config
        observed = self.social_observed_burden(pid, 'individual')
        old = self._personal_defense.get(pid, 0)
        p_old = 1 / (2 + c.defense_effectiveness * old)
        p_new = 1 / (2 + c.defense_effectiveness * (old + c.social_defense_units))
        benefit = (self.social_phenotype(pid)['resistance'] * c.social_resistance_strength
                   * observed['signal'] if self.social_channel_active('individual') else 0.)
        return dict(pid=pid, observed=observed, benefit=benefit,
            marginal_protection=p_old - p_new, cost=c.social_defense_cost,
            net=(p_old - p_new) * benefit - c.social_defense_cost,
            affordable=person.food >= 2 + c.social_defense_cost)

    def _prepare_defense(self):
        super()._prepare_defense()
        if not self.social_channel_active('individual') or not self.config.interpersonal_enabled:
            return
        for person in self.living(adult=True):
            if person.hunger >= 2:
                continue
            choice = self.individual_resistance_incentive(person.pid)
            bought = choice['affordable'] and choice['net'] > 0
            self.social_metrics['individual_defense_choices'] += 1
            if bought:
                amount = self.config.social_defense_cost
                person.food -= amount
                self.outflows['social_defense'] = self.outflows.get('social_defense', 0) + amount
                self._personal_defense[person.pid] = self._personal_defense.get(person.pid, 0) + self.config.social_defense_units
                self.social_metrics['individual_defense_purchases'] += 1
                self.social_metrics['individual_defense_food'] += amount
            self._social_event('individual_resistance', **choice, purchased=bool(bought))

    def participation_incentive(self, pid, society, peers=None, loyal_security=0):
        choice = super().participation_incentive(pid, society, peers, loyal_security)
        if not self.social_channel_active('state'):
            return choice
        observed = self.social_observed_burden(pid, 'state', peers)
        benefit = (self.social_phenotype(pid)['resistance'] * self.config.social_resistance_strength
                   * observed['signal'])
        increment = choice['marginal_pivotality'] * benefit
        choice.update(social_observed_burden=observed, social_resistance_benefit=benefit,
                      social_resistance_increment=increment)
        choice['benefit'] += benefit
        choice['net'] += increment
        # Existing _mobilize pays the same real cost and still risks failure.
        return choice

    def social_policy_scores(self, society, proposal):
        """Own material change plus actor-self, public-cue-conditioned values.

        A state is not a biological organism. Every ballot belongs to a person;
        only existing franchise weights can authorize this fully paid proposal.
        """
        # Deltas include equal-resident shadow claims on public funding, not
        # fictitious physical transfers; all resident children are included.
        delta = proposal['deltas']
        scores = {}
        for voter, _ in self.electorate(society):
            own = delta.get(voter.pid, 0.)
            helping = harm = exploitation = 0.
            if self._recognizes(voter.pid):
                for pid, change in delta.items():
                    if pid == voter.pid:
                        continue
                    if self.recognized_social_match(voter.pid, pid):
                        # Stipulated diminishing need value: meals matter more
                        # than surplus, so paid relief need not be zero-sum utility.
                        need = 1 + max(0, 2 - self.people[pid].food)
                        helping += change * (need if change > 0 else 1)
                        harm += max(0., -change)
                    else:
                        exploitation += max(0., -change)
            phenotype = self.social_phenotype(voter.pid) if self.social_channel_active('state') else dict.fromkeys(('help', 'exploitation', 'resistance'), 0.)
            observed = self.social_observed_burden(voter.pid, 'state')
            scores[voter.pid] = (own + self.config.social_help_strength * phenotype['help'] * helping
                + self.config.social_exploitation_strength * phenotype['exploitation'] * exploitation
                - self.config.social_resistance_strength * phenotype['resistance'] * observed['signal'] * harm)
        return scores

    def _social_state_proposal(self, society, kind, proposer, target):
        c = self.config
        amount = (min(c.social_state_transfer, max(0, 4 - target.food)) if kind == 'help'
                  else min(c.social_state_transfer, max(0, target.food - 2)))
        if amount <= 0:
            return None
        if kind == 'help':
            funding = self._funding_plan(society, amount + c.social_state_cost)
            if funding is None:
                return None
            deltas = {p.pid: -self._burden(p, funding) for p in self.living(society=society)}
            deltas[target.pid] = deltas.get(target.pid, 0.) + amount
        else:
            if proposer.food < 2 + c.social_state_cost:
                return None
            funding = None
            deltas = {target.pid: -amount, proposer.pid: amount - c.social_state_cost}
        return dict(kind=kind, society=society, proposer=proposer.pid, target=target.pid,
                    amount=amount, cost=c.social_state_cost, funding=funding, deltas=deltas)

    def _social_state_phase(self, society):
        """One agenda slot per tick; residents/owners/ruler retain actual franchise."""
        if not self.social_channel_active('state'):
            return
        electorate = self.electorate(society)
        if not electorate:
            return
        # Agenda access follows the same franchise, without genotype-based sorting.
        agenda = sorted((p for p, weight in electorate if weight > 0), key=lambda p: p.pid)
        proposer = agenda[self.tick % len(agenda)]
        residents = [p for p in self.living(society=society) if p.pid != proposer.pid]
        phenotype = self.social_phenotype(proposer.pid)
        candidates = []
        if self._recognizes(proposer.pid):
            if phenotype['help'] > 0:
                needy = [p for p in residents if p.food < 4 and self.recognized_social_match(proposer.pid, p.pid)]
                if needy:
                    candidates.append(self._social_state_proposal(society, 'help', proposer,
                        min(needy, key=lambda p: (p.food, p.pid))))
            if phenotype['exploitation'] > 0:
                targets = [p for p in residents if p.age >= self.config.maturity and p.food > 2
                           and not self.recognized_social_match(proposer.pid, p.pid)]
                if targets:
                    candidates.append(self._social_state_proposal(society, 'extraction', proposer,
                        max(targets, key=lambda p: (p.food, -p.pid))))
        candidates = [proposal for proposal in candidates if proposal is not None]
        if not candidates:
            return
        evaluated = [(proposal, self.social_policy_scores(society, proposal)) for proposal in candidates]
        proposal, scores = max(evaluated, key=lambda pair: pair[1].get(proposer.pid, 0))
        if scores.get(proposer.pid, 0) <= 0:
            return
        self.social_metrics['state_proposals'] += 1
        funding_payload = {'funding': proposal['funding']} if proposal['funding'] is not None else {}
        approved = self.decision(society, 'social_' + proposal['kind'], scores, proposal=proposal, **funding_payload)
        self._social_event('state_decision', proposal=proposal, scores=scores, authorized=approved,
            franchise=[dict(pid=p.pid, weight=weight) for p, weight in electorate])
        if not approved:
            return
        self.social_metrics['state_authorized'] += 1
        target = self.people[proposal['target']]
        amount, cost = proposal['amount'], proposal['cost']
        if proposal['kind'] == 'help':
            funding = proposal['funding']
            bank = self.societies[society]
            if bank['bank'] < funding['bank'] or any(
                    self.people[pid].food < payment + 2 for pid, payment in funding['private'].items()):
                raise RuntimeError('stale social help funding plan')
            bank['bank'] -= funding['bank']
            for pid, payment in funding['private'].items():
                self.people[pid].food -= payment
            target.food += amount
            # An immediate paid transfer, not treaty escrow or a new asset.
            self._strategic_event('funding', purpose='social_help', **funding)
            self._social_event('state_funding', purpose='social_help', **funding)
            for pid, payment in proposal['funding']['private'].items():
                self.political_states[pid]['last_burden'] += payment
            self.political_states[target.pid]['last_relief'] += amount
            self.social_metrics['state_help_food'] += amount
        else:
            proposer.food -= cost
            target.food -= amount
            proposer.food += amount
            self.political_states[target.pid]['last_burden'] += amount
            self.political_states[target.pid]['last_targeted'] += amount
            self._political_rents[proposer.pid] = self._political_rents.get(proposer.pid, 0) + amount
            self.social_metrics['state_extraction_food'] += amount
        self.outflows['social_administration'] = self.outflows.get('social_administration', 0) + cost
        self.social_metrics['state_administration_food'] += cost
        self._social_event('state_transfer', **proposal)

    def _extract(self, society):
        super()._extract(society)
        if self.social_channel_active('state'):
            self._sync_social_traits()
            self._social_state_phase(society)

    def _mobilize(self, society, guards):
        start = len(self.resistance_events)
        super()._mobilize(society, guards)
        if self.social_channel_active('state'):
            choices = [event for event in self.resistance_events[start:] if event['event'] == 'participation']
            self.social_metrics['resistance_choices'] += len(choices)
            self.social_metrics['resistance_marginal_utility'] += sum(event.get('social_resistance_increment', 0.) for event in choices)

    def _inherit_social_traits(self, person):
        a, b = person.parents
        rng, c = self.social_trait_rng, self.config
        source = rng.choice((a, b))
        sources = {'marker': source}
        rate = c.social_recombination if c.social_linkage == 'linked' else .5
        crossovers = []
        for locus in ('recognition', 'help'):
            crossed = rng.random() < rate
            if crossed:
                source = b if source == a else a
            sources[locus] = source
            crossovers.append(crossed)
        for locus in ('exploitation', 'resistance'):
            sources[locus] = rng.choice((a, b))
        inherited = {locus: self.social_genomes[sources[locus]][locus] for locus in SOCIAL_LOCI}
        genome, mutations = dict(inherited), []
        for locus in SOCIAL_LOCI:
            old = genome[locus]
            self.social_trait_ledger[locus]['birth_inherited_' + str(old)] += 1
            if rng.random() < c.social_mutation:
                genome[locus] = 1 - old
                self.social_trait_ledger[locus][f'mutation_{old}_to_{1-old}'] += 1
                mutations.append(locus)
        self.social_genomes[person.pid] = genome
        self._social_genome_records[person.pid] = dict(genome)
        self._social_visible_markers[person.pid] = genome['marker']
        self._social_personal_losses[person.pid] = 0
        self._social_current_losses[person.pid] = 0
        for marker in self._social_origin_markers.values():
            marker['values'][person.pid] = marker['values'].get(sources[marker['locus']], 0)
        self.social_metrics['births'] += 1
        self.social_metrics['mutations'] += len(mutations)
        self.social_trait_events.append(dict(tick=max(self.tick, self._phase_tick), event='social_trait_birth',
            pid=person.pid, parents=list(person.parents), sources=sources, inherited=inherited,
            genome=dict(genome), mutations=mutations, bundle_crossovers=crossovers,
            recombination_rate=rate))

    def _sync_social_traits(self):
        if not self._social_ready or not self.social_active:
            return
        for person in self.people.values():
            if person.pid not in self.social_genomes:
                self._inherit_social_traits(person)
            if not person.alive and person.pid not in self._social_deaths:
                self._social_deaths.add(person.pid)
                genome = self.social_genomes[person.pid]
                for locus, allele in genome.items():
                    self.social_trait_ledger[locus]['deaths_' + str(allele)] += 1
                self.social_metrics['deaths'] += 1
                self.social_trait_events.append(dict(tick=max(self.tick, self._phase_tick),
                    event='social_trait_death', pid=person.pid, genome=dict(genome)))

    def _sync_identities(self):
        super()._sync_identities()
        self._sync_social_traits()

    def _kill(self, person, cause):
        super()._kill(person, cause)
        self._sync_social_traits()

    def introduce_social_trait(self, pid, locus, value, label='focal'):
        self._validate_social_allele(locus, value)
        if not self.social_active or self._social_in_step:
            raise ValueError('social introductions require enabled world between ticks')
        if type(pid) is not int or pid not in self.people or not self.people[pid].alive:
            raise ValueError('social introduction requires a living person')
        if not isinstance(label, str) or not label or label in self._social_origin_markers:
            raise ValueError('social introduction label must be nonempty and unique')
        old, person = self.social_genomes[pid][locus], self.people[pid]
        if old != value:
            self.social_trait_ledger[locus][f'intervention_{old}_to_{value}'] += 1
        self.social_genomes[pid][locus] = value
        self._social_genome_records[pid][locus] = value
        self._social_visible_markers[pid] = self.social_genomes[pid]['marker']
        self._social_origin_markers[label] = dict(locus=locus, values={pid: 1})
        event = dict(tick=self.tick, pid=pid, label=label, locus=locus, old=old, new=value,
            neutral=old == value, group=person.group, society=person.society,
            offspring=person.offspring, matured_offspring=person.matured_offspring)
        self.social_introductions.append(event)
        self.social_trait_events.append(dict(event='social_trait_intervention', **event))
        self._record_social_introductions()
        self.check()
        return dict(event)

    def _social_introduction_outcomes(self):
        result = []
        for intro in self.social_introductions:
            values = self._social_origin_markers[intro['label']]['values']
            alive, focal = self.living(), self.people[intro['pid']]
            mass = sum(values.get(p.pid, 0) for p in alive)
            focal_group = self.living(group=intro['group'])
            local_mass = sum(values.get(p.pid, 0) for p in focal_group)
            result.append(dict(label=intro['label'], tick=self.tick, locus=intro['locus'],
                population=len(alive), marker_mass=mass, marker_frequency=mass / len(alive) if alive else None,
                focal_group=intro['group'], focal_group_population=len(focal_group),
                focal_group_marker_mass=local_mass,
                focal_group_marker_frequency=local_mass / len(focal_group) if focal_group else None,
                origin_alive=focal.alive, origin_offspring=focal.offspring - intro['offspring'],
                origin_matured_offspring=focal.matured_offspring - intro['matured_offspring'],
                focal_allele_count=sum(self.social_genomes[p.pid][intro['locus']] == intro['new'] for p in alive)))
        return result

    def _record_social_introductions(self):
        self.social_introduction_trajectories = [row for row in self.social_introduction_trajectories if row['tick'] != self.tick]
        self.social_introduction_trajectories.extend(self._social_introduction_outcomes())

    def _social_selection(self, before, birth_start):
        living = self.living()
        n, n_after = len(before), len(living)
        births = [p for p in self.people.values() if p.pid >= birth_start]
        weights = {pid: float(self.people[pid].alive) for pid in before}
        for child in births:
            for parent in child.parents:
                weights[parent] += .5
        inherited = {e['pid']: e['inherited'] for e in self.social_trait_events
                     if e['event'] == 'social_trait_birth' and e['pid'] >= birth_start}
        if abs(sum(weights.values()) - n_after) > 1e-10:
            raise RuntimeError('social parental fitness weights do not match population')
        for locus in SOCIAL_LOCI:
            mean = sum(x['genome'][locus] for x in before.values()) / n if n else None
            after = sum(self.social_genomes[p.pid][locus] for p in living) / n_after if n_after else None
            row = dict(tick=self.tick, locus=locus, initial_population=n, final_population=n_after,
                       before_mean=mean, after_mean=after)
            if not n or not n_after:
                row.update(selection=None, within=None, between=None, transmission=None, residual=None,
                           undefined_reason='empty_start' if not n else 'extinction')
            else:
                mean_w = n_after / n
                selection = sum((weights[pid] - mean_w) * (value['genome'][locus] - mean)
                                for pid, value in before.items()) / n_after
                within = between = 0.
                for group in {v['group'] for v in before.values()}:
                    ids = [pid for pid, value in before.items() if value['group'] == group]
                    group_z = sum(before[pid]['genome'][locus] for pid in ids) / len(ids)
                    group_w = sum(weights[pid] for pid in ids) / len(ids)
                    within += sum((weights[pid] - group_w) * (before[pid]['genome'][locus] - group_z) for pid in ids) / n_after
                    between += len(ids) * (group_w - mean_w) * (group_z - mean) / n_after
                sampling = sum(inherited[p.pid][locus] - .5 * sum(before[parent]['genome'][locus] for parent in p.parents) for p in births) / n_after
                mutation = sum(self.social_genomes[p.pid][locus] - inherited[p.pid][locus] for p in births) / n_after
                survival_fraction = sum(self.people[pid].alive for pid in before) / n
                survival = sum((float(self.people[pid].alive) - survival_fraction) * (value['genome'][locus] - mean)
                               for pid, value in before.items()) / n_after
                row.update(mean_fitness=mean_w, selection=selection, within=within, between=between,
                    transmission=sampling + mutation, sampling_transmission=sampling, mutation_transmission=mutation,
                    survival_selection=survival, reproduction_selection=selection - survival,
                    residual=after - mean - selection - sampling - mutation, undefined_reason=None)
            self.social_selection_decomposition.append(row)

    def step(self):
        if not self.social_active:
            return super().step()
        before = {p.pid: dict(group=p.group, genome=dict(self.social_genomes[p.pid])) for p in self.living()}
        birth_start = self.next_id
        self._social_in_step = True
        self._social_current_losses = dict.fromkeys(self.people, 0)
        try:
            super().step()
            self._sync_social_traits()
            self._social_selection(before, birth_start)
            self._social_personal_losses = dict(self._social_current_losses)
            self._record_social_introductions()
            self.social_trajectories.append(dict(tick=self.tick, population=len(self.living()),
                counts=self._social_trait_counts(), metrics=dict(self.social_metrics)))
        finally:
            self._social_in_step = False
        self.check()

    def check(self):
        super().check()
        if not self._social_ready or not self.social_active or self._social_in_step:
            return
        if set(self.social_genomes) != set(self.people) or set(self._social_genome_records) != set(self.people):
            raise RuntimeError('missing social genome')
        for pid, genome in self.social_genomes.items():
            if genome != self._social_genome_records[pid]:
                raise RuntimeError('unaudited social genome change')
            if set(genome) != set(SOCIAL_LOCI) or any(type(x) is not int or x not in (0, 1) for x in genome.values()):
                raise RuntimeError('invalid social genome')
            if self._social_visible_markers[pid] != genome['marker']:
                raise RuntimeError('social marker expression out of sync')
        counts = self._social_trait_counts()
        for locus in SOCIAL_LOCI:
            ledger = self.social_trait_ledger[locus]
            for allele in (0, 1):
                other = 1 - allele
                expected = (self.initial_social_trait_counts[locus][str(allele)]
                    + ledger[f'birth_inherited_{allele}'] + ledger[f'mutation_{other}_to_{allele}']
                    - ledger[f'mutation_{allele}_to_{other}'] - ledger[f'deaths_{allele}']
                    + ledger[f'intervention_{other}_to_{allele}'] - ledger[f'intervention_{allele}_to_{other}'])
                if expected != counts[locus][str(allele)]:
                    raise RuntimeError('social allele event identity violated: ' + locus)
        if self.social_metrics['births'] != sum(s['births'] for s in self.societies) or self.social_metrics['deaths'] != sum(s['deaths'] for s in self.societies):
            raise RuntimeError('social demographic ledger mismatch')
        for bucket, metric in (('social_defense', 'individual_defense_food'), ('social_administration', 'state_administration_food')):
            if self.outflows.get(bucket, 0) != self.social_metrics[metric]:
                raise RuntimeError('social paid-cost identity violated')
        for row in self.social_selection_decomposition[-len(SOCIAL_LOCI):]:
            if row['residual'] is not None and (abs(row['residual']) > 1e-10 or abs(row['selection'] - row['within'] - row['between']) > 1e-10):
                raise RuntimeError('social selection identity violated')

    def report(self):
        report = super().report()
        report.update(model='inherited_social_reaction_norms_v0.9', social_active=self.social_active,
            social_loci=list(SOCIAL_LOCI), initial_social_trait_hash=self.initial_social_trait_hash,
            initial_social_genomes={pid: dict(g) for pid, g in self.initial_social_genomes.items()},
            initial_social_trait_counts=self.initial_social_trait_counts,
            social_genomes={pid: dict(g) for pid, g in self.social_genomes.items()},
            social_visible_markers=dict(self._social_visible_markers),
            social_trait_counts=self._social_trait_counts() if self.social_active else self.initial_social_trait_counts,
            social_trait_ledger={locus: dict(ledger) for locus, ledger in self.social_trait_ledger.items()},
            social_trait_events=list(self.social_trait_events), social_events=list(self.social_events),
            social_metrics=dict(self.social_metrics), social_selection_decomposition=list(self.social_selection_decomposition),
            social_trajectories=list(self.social_trajectories), social_introductions=list(self.social_introductions),
            social_introduction_outcomes=self._social_introduction_outcomes(),
            social_introduction_trajectories=list(self.social_introduction_trajectories))
        report['limits'].extend([
            'v0.9 loci are hypothetical haploid reaction norms, not identified human genes, clinical sociopathy, ethnic innate differences, or guarantees of political immunity',
            'Selfish-gene accounting concerns allele transmission and is not synonymous with selfish behavior, conscious gene intent, or a recommendation for discrimination',
            'New marker/recognition/help loci extend the v0.7 synthetic signal design in a separately audited block; the v0.7 signal and ancestry-based v0.8 extraction remain distinct legacy controls',
            'Marker matching, arbitrary ancestry-tag matching, and recognized close genealogical kinship are separate assay modes; initial social genomes use independent draws and are never assigned from ancestry or regime',
            'Displayed markers do not certify helping alleles: false beards can receive help; recognition is noisy, linkage can break, mutation can create mismatches, and no linkage setting guarantees evolutionary stability',
            'The state has no genome: an enfranchised actor obtains one rotating agenda slot, individual utility ballots face the inherited franchise, actual transfers and administration costs are conserved',
            'State help uses a public funding plan and may tax dissenters; state extraction transfers a target surplus to the proposing actor after franchise approval, with no production or immunity bonus',
            'New resistance uses observed theft or political burden, not hidden motives; personal defense costs food and political participation values only marginal contest success and keeps inherited costs, sanctions and failure risk',
            'New off-expression controls disable only v0.9 behavior; earlier v0.4-v0.8 genetic/cultural and institutional channels remain unless separately disabled; full social-layer disable reproduces v0.8 physical trajectories',
            'State and personal aid/exploitation counters report realized actions while the channel is enabled, not a causal attribution of every transfer to a locus; paired interventions are needed for causal differences',
            'Origin markers follow sampled parental sources at the introduced locus and can survive allele mutation; they are not pedigree shares, group essence, or certificates of an ESS',
        ])
        return report


def run(seed=0, config=SocialGeneticsConfig(), regimes=REGIMES, initial_override=None,
        trait_override=None, social_trait_override=None):
    world = SocialGeneticsWorld(seed, config, regimes, initial_override, trait_override, social_trait_override)
    for _ in range(config.horizon):
        world.step()
    return world.report()
