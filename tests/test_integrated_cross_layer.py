"""Independent new-engine contracts; no historical study or fixture imports."""
from copy import deepcopy
from dataclasses import replace
import unittest

from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.circular_resources import ResourceTechnology, ResourcePlan, ResourceOrder
from institutional_lab.circular_recruitment import TickPlan, SitePlan
from validation.integrated_development.audit import numerical_audit, snapshot, digest
from validation.integrated_development.run import build_case, run_case
from validation.integrated_development.scenarios import CASES


class IntegratedCrossLayerTests(unittest.TestCase):
    def test_fixed_manifest_has_bounded_seed_zero_diagnostics(self):
        self.assertEqual(len(CASES), 15)
        self.assertTrue(all(0 < c.ticks <= 12 for c in CASES))
        self.assertEqual(len({c.name for c in CASES}), 15)

    def test_all_manifest_trajectories_preserve_independent_invariants(self):
        for case in CASES:
            with self.subTest(case=case.name):
                result=run_case(case)
                self.assertNotEqual(result['status'], 'error', result.get('traceback'))
                self.assertEqual(len(result['history']), case.ticks)
                self.assertTrue(all(row['food_biomass_balance']==0 for row in result['history']))
                # Missing interaction witnesses remain explicit blockers in the
                # diagnostic report. This assertion is numerical, not coverage.
                self.assertEqual(result['status']=='blocked', bool(result['missing_witnesses']))

    def test_seed_zero_replays_initial_state_actions_and_events(self):
        a,b=build_case(CASES[0]),build_case(CASES[0])
        self.assertEqual(digest(snapshot(a)),digest(snapshot(b)))
        for _ in range(3):
            a.step();b.step();numerical_audit(a);numerical_audit(b)
            self.assertEqual(snapshot(a),snapshot(b))
            self.assertEqual(a.mechanism_events,b.mechanism_events)
            self.assertEqual(a.conflict_events,b.conflict_events)
            self.assertEqual(a.resistance_events,b.resistance_events)

    def test_invalid_actions_preflight_without_stock_or_action_mutation(self):
        w=build_case(CASES[0]); before=deepcopy((snapshot(w),w.mechanism_actions))
        with self.assertRaises(ValueError):
            w.set_actions([dict(rebate=0),dict(divert=True),dict(rebate=True)])
        self.assertEqual(before,(snapshot(w),w.mechanism_actions))

    def test_zero_energy_industry_rejection_preserves_material_and_releases_worker(self):
        config=replace(build_case(CASES[0]).config,conflict_enabled=False,resistance_enabled=False,
                       fertility_probability_low=0.,fertility_probability_high=0.,exit_enabled=False)
        w=IntegratedSocietyWorld(seed=0,config=config,technology=ResourceTechnology(delivered_energy=0))
        worker=w.living(group=0,adult=True)[0].pid
        w.resource_controller=lambda world:TickPlan(sites=(SitePlan(0,ResourcePlan((ResourceOrder('mine'),)),(worker,)),))
        before=[s.virgin for s in w.resource_states]
        w.step();numerical_audit(w)
        self.assertEqual(before,[s.virgin for s in w.resource_states])
        self.assertTrue(any(e['event']=='plan_rejected' and e['reason']=='energy' for e in w.circular_events))
        self.assertNotIn(worker,w.circular_reserved)
        self.assertIn(worker,w._worked_this_tick)
        self.assertFalse(any(e['event']=='cash_dividend' for e in w.mechanism_events))

    def test_zero_fee_does_not_waive_admission_liquidity_and_quote_is_pure(self):
        w=build_case(CASES[0]); w.config=replace(w.config,movement_fee_per_adult=0)
        w.mechanism_config=w.config
        home=w.households(0)[0]
        before=snapshot(w)
        rngs={k:v.getstate() for k,v in vars(w).items() if hasattr(v,'getstate')}
        quote=w.admission_quote(home,1)
        self.assertFalse(quote['accepted'])
        self.assertEqual(quote['reason'],'current_public_liquidity')
        self.assertEqual(before,snapshot(w))
        self.assertEqual(rngs,{k:v.getstate() for k,v in vars(w).items() if hasattr(v,'getstate')})

    def test_zero_fertility_preserves_trait_tracking_but_no_births(self):
        w=build_case(CASES[12])
        for _ in range(3):w.step();numerical_audit(w)
        self.assertFalse(any(e['event']=='birth' for e in w.reproductive_events))
        self.assertTrue(w.reproductive_genomes)

    def test_real_births_have_paid_endowment_and_all_parental_trait_sources(self):
        w=build_case(CASES[3])
        for _ in range(3):w.step();numerical_audit(w)
        births=[e for e in w.reproductive_events if e['event']=='birth']
        self.assertTrue(births, 'required actual birth witness absent')
        self.assertGreater(sum(e['endowment'] for e in births),0)
        self.assertEqual(sum(e['cost'] for e in births),w.outflows['reproduction'])
        self.assertEqual(sum(e['endowment'] for e in births),w.reproductive_metrics['birth_endowment_food'])
        for stream,name,genomes in ((w.trait_events,'trait_birth',w.genomes),
                (w.social_trait_events,'social_trait_birth',w.social_genomes),
                (w.reproductive_trait_events,'reproductive_birth',w.reproductive_genomes)):
            records={e['pid']:e for e in stream if e['event']==name}
            for birth in births:
                event=records[birth['pid']]
                self.assertEqual(set(event['parents']),set(birth['parents']))
                self.assertFalse(event['mutations'])
                self.assertEqual(event['genome'],event['inherited'])
                for locus,source in event['sources'].items():
                    self.assertIn(source,birth['parents'])
                    self.assertEqual(event['inherited'][locus],genomes[source][locus])

    def test_cash_dividends_bounded_by_actual_treasury_and_not_private_harvest(self):
        w=build_case(CASES[0])
        for _ in range(3):w.step();numerical_audit(w)
        taxes=[e for e in w.adapter_ledger.events if e['cause']=='explicit_private_tax']
        self.assertTrue(taxes)
        dividends=[e for e in w.mechanism_events if e['event']=='cash_dividend']
        self.assertTrue(dividends)
        for e in taxes:
            self.assertTrue(e['source'].startswith('person:'))
            self.assertTrue(e['destination'].startswith('bank:'))
        for e in w.mechanism_events:
            if e['event']=='cash_settlement':
                self.assertLessEqual(e['spent'],e['authorized_cash'])
                self.assertLessEqual(e['authorized_cash'],e['cash_limit'])
                self.assertEqual(e['bank_before']-e['bank_after'],e['spent'])
                self.assertGreaterEqual(e['bank_after'],min(e['bank_before'],w.config.treasury_reserve))

    def test_public_marker_aid_cannot_read_targets_hidden_help_allele(self):
        config=replace(build_case(CASES[0]).config, social_recognition_error=0.,
                       social_help_strength=1., aid_probability=0.)
        w=IntegratedSocietyWorld(seed=0,config=config,
            social_trait_override=dict(marker=1,recognition=1,help=1,exploitation=0,resistance=0))
        donor,target=w.people[0],w.people[1]
        probability=w.aid_probability(donor,target)
        self.assertEqual(probability,1.)
        w.introduce_social_trait(target.pid,'help',0,label='development_falsebeard')
        self.assertEqual(w.aid_probability(donor,target),probability)
        self.assertEqual(w.social_genomes[target.pid]['help'],0)
        self.assertEqual(w.observable_social_marker(target.pid),1)
        # Continue the actual integrated scheduler after the audited intervention.
        w.step();numerical_audit(w)
        self.assertTrue(w.social_events)

    def test_conflict_and_social_ablation_channels_are_actually_quiet(self):
        for index in (10,11,14):
            w=build_case(CASES[index])
            for _ in range(3):w.step();numerical_audit(w)
            if index==10:
                self.assertFalse(any(e['event'] in ('raid','theft','aid') for e in w.conflict_events))
                self.assertEqual(w.outflows.get('conflict_raid',0),0)
            elif index==11:
                self.assertFalse(any(e['event']=='coalition_contest' for e in w.resistance_events))
                self.assertEqual(w.outflows.get('political_repression',0),0)
            else:
                self.assertFalse(any(e['event']=='state_decision' for e in w.social_events))
                self.assertEqual(w.social_metrics['individual_aid_choices'],0)

    def test_actual_raid_theft_and_industry_share_one_labor_budget(self):
        w=build_case(CASES[1]);w.config=replace(w.config,ideology_raid_values=(20.,20.,20.,20.));w.mechanism_config=w.config
        excluded=set(); reserved=set()
        for _ in range(6):
            w.step();numerical_audit(w)
            excluded.update(w._displaced);reserved.update(w.circular_reserved)
            self.assertFalse(w._displaced & w.circular_reserved)
        self.assertTrue(excluded);self.assertTrue(reserved)
        self.assertTrue(any(e['event']=='raid' for e in w.conflict_events))
        self.assertTrue(any(e['event']=='theft' for e in w.conflict_events))
        self.assertTrue(any(e['event']=='plan_committed' for e in w.circular_events))
        self.assertGreater(w.outflows['conflict_raid'],0)
        self.assertGreater(w.outflows['conflict_theft'],0)

    def test_real_coalition_turnover_is_paid_not_counter_fabrication(self):
        w=build_case(CASES[2])
        for _ in range(8):w.step();numerical_audit(w)
        replacements=[e for e in w.resistance_events if e['event']=='replacement' and e['installed']]
        contests=[e for e in w.resistance_events if e['event']=='coalition_contest']
        self.assertTrue(replacements)
        for event in replacements:
            self.assertTrue(any(c['tick']==event['tick'] and c['society']==event['society']
                and c['won'] and c['installed'] for c in contests))
            self.assertEqual(event['transition_paid'],event['bank_paid']+sum(event['private_paid'].values()))
            self.assertEqual(event['transition_paid'],w.config.transition_cost)
        self.assertEqual(w.outflows['political_transition'],sum(e['transition_paid'] for e in replacements))

    def test_fullstep_successor_gets_real_issuer_cash_after_actual_parent_death(self):
        # Novel accelerated lifecycle, declared before execution; high opening
        # wealth and a legal levy fund cash, not a fabricated income receipt.
        w=IntegratedSocietyWorld(seed=0,config=IntegratedConfig(environment='abundant',
            founders_per_group=8,initial_food=60,maximum_age=7,maturity=2,
            private_tax_per_adult=4,distribution_cash_limit=12,
            fertility_probability_low=1.,fertility_probability_high=1.,
            status_threshold=100,trace=True))
        for _ in range(8):w.step();numerical_audit(w)
        successors=[e for e in w.mechanism_events if e['event']=='claim_succession' and e['beneficiary'] is not None]
        dividends=[e for e in w.mechanism_events if e['event']=='cash_dividend']
        paid=[(s,d) for s in successors for d in dividends if d['group']==s['group']
             and d['slot_id']==s['slot_id'] and d['pid']==s['beneficiary'] and d['tick']>=s['tick']]
        self.assertTrue(paid,'required actual successor-slot payment absent')
        for succession,payment in paid:
            self.assertFalse(w.people[succession['previous']].alive)
            ancestor=succession['previous'];frontier=[succession['beneficiary']];seen=set()
            while frontier:
                pid=frontier.pop();seen.add(pid)
                frontier.extend(p for p in w.people[pid].parents if p not in seen)
            self.assertIn(ancestor,seen)
            entries=[e for e in w.adapter_ledger.events if e['cause']=='cash_dividend'
                and e['tick']==payment['tick'] and e['destination']=='person:'+str(payment['pid'])
                and e.get('slot_id')==payment['slot_id'] and e['source']=='bank:'+str(payment['group'])]
            self.assertEqual(len(entries),1)
            self.assertEqual(entries[0]['amount'],payment['amount'])
        escrow_entries=[e for e in w.adapter_ledger.events if e['cause']=='dividend_escrow']
        self.assertTrue(escrow_entries,'required actual dormant-slot escrow allocation absent')
        for group,pool in enumerate(w.claim_escrow):
            for slot_id,stock in pool.items():
                account=f'escrow:{group}:{slot_id}'
                incoming=sum(e['amount'] for e in w.adapter_ledger.events if e['destination']==account)
                outgoing=sum(e['amount'] for e in w.adapter_ledger.events if e['source']==account)
                self.assertEqual(stock,incoming-outgoing)
        # Existing escrow is counted once. This lifecycle has no resurrected or
        # newly introduced heir, so a positive dormant-escrow release is not
        # claimed; conditional release-source checks supplement actual deposits.
        for e in w.adapter_ledger.events:
            if e['cause']=='claim_escrow_release':
                self.assertTrue(e['source'].startswith('escrow:'))
                self.assertTrue(e['destination'].startswith('person:'))
        self.assertEqual(len({e['id'] for e in w.adapter_ledger.events}),len(w.adapter_ledger.events))

    def test_falsebeard_hidden_help_and_exploitation_preserve_immediate_observation(self):
        config=replace(build_case(CASES[0]).config,verification_scope='all_recipients',
                       verification_probability=1.,verification_accuracy=1.)
        a,b=IntegratedSocietyWorld(seed=0,config=config),IntegratedSocietyWorld(seed=0,config=config)
        for locus in ('help','exploitation'):
            b.introduce_social_trait(1,locus,1-b.social_genomes[1][locus],label='hidden_target_'+locus)
        self.assertEqual(a.observable_social_marker(1),b.observable_social_marker(1))
        self.assertEqual(a.identities,b.identities)
        self.assertEqual(a._recent_contribution,b._recent_contribution)
        self.assertEqual(a.affinity(0,1),b.affinity(0,1))
        self.assertEqual(a.verification_probability(a.people[0]),b.verification_probability(b.people[0]))
        self.assertEqual(a.aid_probability(a.people[0],a.people[1]),b.aid_probability(b.people[0],b.people[1]))
        # Immediate paid observation consumes identical funds/draws. Later actor
        # behavior may diverge, so no whole-trajectory neutrality is asserted.
        self.assertEqual(a._verify(a.people[0],a.people[1]),b._verify(b.people[0],b.people[1]))
        self.assertEqual(a.conflict_rng.getstate(),b.conflict_rng.getstate())
        self.assertEqual(a.outflows,b.outflows)
        self.assertEqual([p.food for p in a.people.values()],[p.food for p in b.people.values()])
        numerical_audit(a);numerical_audit(b)

    def test_bias_off_admission_is_symmetric_under_identity_relabeling(self):
        w=build_case(CASES[0]);w.step();numerical_audit(w)
        w.config=replace(w.config,ancestry_bias=0.,ideology_bias=0.,organization_bias=0.,ideology_preferences_enabled=False)
        w.mechanism_config=w.config
        home=w.households(0)[0];before=w.admission_quote(home,1)
        foods=[p.food for p in w.people.values()];resources=[s.report() for s in w.resource_states]
        for pid,p in w.people.items():
            p.tag=(p.tag+1)%4
            identity=w.identities[pid]
            identity.ancestry=(identity.ancestry+1)%4
            identity.ideology=(identity.ideology+2)%4
            identity.organization=(identity.organization+3)%4
        self.assertEqual(before,w.admission_quote(home,1))
        self.assertEqual(foods,[p.food for p in w.people.values()])
        self.assertEqual(resources,[s.report() for s in w.resource_states])
        self.assertEqual(w.affinity(0,1),.5)

    def test_fullstep_turnover_stale_old_actor_audit_and_current_stipend(self):
        w=build_case(CASES[2]);announced=list(w.executives)
        w.set_actions([dict(divert=True,divert_actor=pid) for pid in announced])
        authority_at_settlement={};original=w._tax_and_settle
        def observe_settlement():
            original()
            authority_at_settlement[w.tick]=list(w.executives)
        w._tax_and_settle=observe_settlement  # Observation only, no decision override.
        for _ in range(4):w.step();numerical_audit(w)
        replacement=[e for e in w.resistance_events if e['event']=='replacement' and e['installed']]
        self.assertTrue(replacement)
        stale=[e for e in w.mechanism_events if e['event']=='stale_audit_ignored']
        self.assertTrue(stale,'required naturally scheduled stale-actor audit absent')
        for e in stale:
            self.assertNotEqual(e['pid'],e['current'])
            self.assertTrue(any(d['event']=='executive_diversion' and d['pid']==e['pid']
                and d['group']==e['group'] and d['tick']<e['tick'] for d in w.mechanism_events))
        stipends=[e for e in w.mechanism_events if e['event']=='executive_stipend']
        self.assertTrue(stipends)
        for e in stipends:self.assertEqual(e['pid'],authority_at_settlement[e['tick']][e['group']])
        for e in w.mechanism_events:
            if e['event']=='executive_diversion':self.assertEqual(e['pid'],announced[e['group']])
        for e in replacement:
            if e['controller']!=announced[e['society']]:
                self.assertFalse(any(d['event']=='executive_diversion' and d['group']==e['society']
                    and d['tick']==e['tick'] for d in w.mechanism_events))

    def test_identity_coefficients_only_change_declared_immediate_terms(self):
        w=build_case(CASES[0]);w.step();numerical_audit(w)
        # Fixed public identities isolate orthogonal affiliation coefficients.
        a,b=w.identities[0],w.identities[1]
        a.ancestry=b.ancestry=0;a.ideology=0;b.ideology=1
        a.organization=0;b.organization=1
        home=w.households(0)[0];admission=w.admission_quote(home,1)
        material=([p.food for p in w.people.values()],[s.report() for s in w.resource_states])
        w.config=replace(w.config,ancestry_bias=1.,ideology_bias=0.,organization_bias=0.)
        self.assertEqual(w.affinity(0,1),1.)
        doctrine=w.preferences(0)
        w.config=replace(w.config,ancestry_bias=0.,ideology_bias=1.)
        self.assertEqual(w.affinity(0,1),0.);self.assertEqual(w.preferences(0),doctrine)
        w.config=replace(w.config,ideology_bias=0.,organization_bias=1.)
        self.assertEqual(w.affinity(0,1),0.);self.assertEqual(w.preferences(0),doctrine)
        affinity=w.affinity(0,1)
        vector=list(w.config.ideology_raid_values);vector[0]+=3.
        w.config=replace(w.config,ideology_raid_values=tuple(vector))
        changed=w.preferences(0)
        self.assertEqual(changed['raid']-doctrine['raid'],3.)
        self.assertEqual(changed['solidarity'],doctrine['solidarity'])
        self.assertEqual(changed['promise'],doctrine['promise'])
        self.assertEqual(w.affinity(0,1),affinity)
        self.assertEqual(w.admission_quote(home,1),admission)
        self.assertEqual(material,([p.food for p in w.people.values()],[s.report() for s in w.resource_states]))

    def test_actual_high_rent_extraction_funds_real_security_repression(self):
        # Deliberately high rents make security economically relevant; no
        # response kind, guard count, coalition outcome or counter is injected.
        w=IntegratedSocietyWorld(seed=0,config=IntegratedConfig(environment='abundant',
            initial_food=60,founders_per_group=10,maximum_age=18,private_tax_per_adult=1,
            extraction_cap=20,extraction_risk_weight=0.,grievance_learning=1.,
            grievance_decay=0.,trace=True))
        for _ in range(4):w.step();numerical_audit(w)
        responses=[e for e in w.resistance_events if e['event']=='ruler_response' and e['selected']['kind']=='security']
        self.assertTrue(responses)
        paid=0
        for event in responses:
            selected=event['selected'];guards=selected['guards']
            self.assertTrue(guards)
            self.assertEqual(sum(selected['funding'].values()),selected['amount'])
            self.assertEqual(selected['amount'],len(guards)*(w.config.security_wage+w.config.repression_cost))
            paid+=len(guards)*w.config.repression_cost
        self.assertGreater(paid,0)
        self.assertEqual(paid,w.outflows['political_repression'])

    def test_real_opening_finance_and_closing_tax_rebate_have_correct_political_timing(self):
        w=build_case(CASES[0]);w.set_actions([dict(rebate=2) for _ in range(3)])
        seen={};original=w._learn_grievance
        def observe_learning(society):
            for p in w.living(society=society):
                seen[(w.tick,p.pid)]=dict(w.political_states[p.pid],nutrition=p.nutrition,age=p.age)
            original(society)
        w._learn_grievance=observe_learning
        w.step();numerical_audit(w)
        opening=[r for r in w.integrated_fiscal_signals if r['cause'].startswith('opening_')]
        closing=[r for r in w.integrated_fiscal_signals if r['cause'] in ('explicit_private_tax','resident_rebate')]
        self.assertTrue(opening);self.assertTrue(closing)
        self.assertTrue(any(r['cause']=='resident_rebate' for r in closing))
        for r in opening:
            self.assertEqual((r['paid_tick'],r['applied_tick']),(1,1))
            self.assertGreaterEqual(seen[(1,r['pid'])]['last_burden'],r['burden'])
        for r in closing:self.assertIsNone(r['applied_tick'])
        w.step();numerical_audit(w)
        for r in closing:
            self.assertEqual(r['available_tick'],2)
            self.assertEqual(r['applied_tick'],2)
            if (2,r['pid']) in seen:
                self.assertGreaterEqual(seen[(2,r['pid'])]['last_burden'],r['burden'])
                self.assertGreaterEqual(seen[(2,r['pid'])]['last_relief'],r['relief'])
        for e in w.resistance_events:
            if e['event']=='grievance_learning':
                state=seen[(e['tick'],e['pid'])]
                expected=min(1.,.5*state['last_burden']+.25*state['last_targeted']
                    +(.25*(2-min(2,state['nutrition'])) if state['age']>0 else 0.)
                    +.5*state['last_repression'])
                self.assertEqual(e['observation'],expected)
        observed=[e['signal_id'] for e in w.mechanism_events if e['event']=='integrated_fiscal_signal_observed']
        self.assertEqual(len(observed),len(set(observed)))

    def test_social_help_policy_weight_changes_only_its_declared_public_need_term(self):
        config=replace(build_case(CASES[0]).config,social_recognition_error=0.)
        w=IntegratedSocietyWorld(seed=0,config=config,
            social_trait_override=dict(marker=1,recognition=1,help=1,exploitation=0,resistance=0))
        w.step();numerical_audit(w)
        electorate=w.electorate(0);self.assertTrue(electorate)
        voter=electorate[0][0];target=next(p for p in w.living() if p.pid!=voter.pid)
        proposal={'deltas':{voter.pid:-2,target.pid:1}}
        before=([p.food for p in w.people.values()],w.executives,w.inventory())
        w.config=replace(w.config,social_help_strength=0.)
        zero=w.social_policy_scores(0,proposal)[voter.pid]
        w.config=replace(w.config,social_help_strength=1.)
        one=w.social_policy_scores(0,proposal)[voter.pid]
        if w.recognized_social_match(voter.pid,target.pid):
            self.assertEqual(one-zero,w.social_phenotype(voter.pid)['help']*(1+max(0,2-target.food)))
        else:self.assertEqual(one,zero)
        self.assertEqual(before,([p.food for p in w.people.values()],w.executives,w.inventory()))

    def test_fullstep_mutation_extreme_in_all_four_trait_ledgers_with_finance_migration(self):
        w=IntegratedSocietyWorld(seed=0,config=IntegratedConfig(environment='abundant',
            founders_per_group=8,initial_food=60,maximum_age=7,maturity=2,
            private_tax_per_adult=4,distribution_cash_limit=12,
            fertility_probability_low=1.,fertility_probability_high=1.,
            status_threshold=100,trace=True,genetic_mutation=1.,trait_mutation=1.,
            social_mutation=1.,reproductive_mutation=1.),initial_override={'gene':0})
        for _ in range(8):w.step();numerical_audit(w)
        births=[e for e in w.reproductive_events if e['event']=='birth']
        self.assertTrue(births)
        first=[e for e in births if all(pid<24 for pid in e['parents'])]
        self.assertTrue(first)
        self.assertTrue(all(w.people[e['pid']].gene==1 for e in first))
        self.assertEqual(w.gene_events['mutation_0_to_1']+w.gene_events['mutation_1_to_0'],len(births))
        for stream,name,ledger in ((w.trait_events,'trait_birth',w.trait_ledger),
                (w.social_trait_events,'social_trait_birth',w.social_trait_ledger),
                (w.reproductive_trait_events,'reproductive_birth',w.reproductive_trait_ledger)):
            records=[e for e in stream if e['event']==name]
            self.assertEqual({e['pid'] for e in records},{e['pid'] for e in births})
            for event in records:
                self.assertEqual(set(event['mutations']),set(event['genome']))
                for locus,value in event['inherited'].items():
                    self.assertEqual(event['genome'][locus],1-value)
            for locus,counts in ledger.items():
                self.assertEqual(counts['mutation_0_to_1']+counts['mutation_1_to_0'],len(births))
        self.assertTrue(any(e['event']=='cash_dividend' for e in w.mechanism_events))
        self.assertTrue(any(e['event']=='migration_committed' for e in w.mechanism_events))
        self.assertGreater(sum(e['endowment'] for e in births),0)

    def test_fullstep_complementary_roles_actual_births_finance_and_migration(self):
        w=IntegratedSocietyWorld(seed=0,config=IntegratedConfig(environment='abundant',
            founders_per_group=8,initial_food=60,maximum_age=7,maturity=2,
            private_tax_per_adult=4,distribution_cash_limit=12,
            fertility_probability_low=1.,fertility_probability_high=1.,
            status_threshold=100,trace=True,reproductive_roles='complementary'),
            reproductive_trait_override={'pair_capacity':1,'fertility':1,'investment':1})
        for _ in range(8):w.step();numerical_audit(w)
        births=[e for e in w.reproductive_events if e['event']=='birth']
        self.assertTrue(births)
        role_zero=set();role_one_counts={}
        for e in births:
            a,b=e['parents']
            self.assertNotEqual(w.reproductive_roles[a],w.reproductive_roles[b])
            for pid in (a,b):
                key=(e['tick'],pid)
                if w.reproductive_roles[pid]==0:
                    self.assertNotIn(key,role_zero);role_zero.add(key)
                else:role_one_counts[key]=role_one_counts.get(key,0)+1
        self.assertTrue(any(n>=2 for n in role_one_counts.values()),'required funded second-bond role-one birth absent')
        self.assertGreater(sum(e['endowment'] for e in births),0)
        self.assertEqual(sum(e['cost'] for e in births),w.outflows['reproduction'])
        self.assertTrue(any(e['event']=='cash_dividend' for e in w.mechanism_events))
        self.assertTrue(any(e['event']=='migration_committed' for e in w.mechanism_events))

    def test_bad_receipt_labels_not_invented_from_net_observations(self):
        w=build_case(CASES[0]);w.step();numerical_audit(w)
        self.assertTrue(w.observations)
        self.assertTrue(all('NOT transaction receipt' in row['measurement'] for row in w.observations))
        self.assertTrue(all('credits' not in row and 'debits' not in row for row in w.observations))
        ticks={e['tick'] for e in w.phase_events if e['phase']=='final_audit'}
        self.assertEqual(ticks,{1})


if __name__=='__main__':unittest.main()
