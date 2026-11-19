from copy import deepcopy
import json
from pathlib import Path
import unittest
from institutional_lab.integrated_society import IntegratedConfig, IntegratedSocietyWorld
from institutional_lab.migration_admission_audit import AdmissionAuditWorld,context,evaluate,run
from institutional_lab.exit_placement_assay import SETTINGS
from institutional_lab.paired_exit_assay import _rng_states
from institutional_lab.multilevel import REGIMES

class AdmissionAuditTests(unittest.TestCase):
    def test_read_only_engine_parity(self):
        for env in ('abundant','constrained'):
            cfg=IntegratedConfig(**dict(SETTINGS,environment=env,horizon=4,exit_enabled=True))
            audit=AdmissionAuditWorld(seed=0,config=cfg,regimes=REGIMES)
            plain=IntegratedSocietyWorld(seed=0,config=cfg,regimes=REGIMES)
            for _ in range(4):
                audit.step();plain.step();audit.check();plain.check()
                self.assertEqual(audit.report(),plain.report())
                self.assertEqual(audit.people,plain.people)
                self.assertEqual(audit.observations,plain.observations)
                self.assertEqual(audit.mechanism_events,plain.mechanism_events)
                self.assertEqual(_rng_states(audit),_rng_states(plain))
                self.assertEqual(audit._admission_phase_open,None)
            actual=[e for e in plain.mechanism_events if e['event'] in ('migration_committed','migration_rejected')]
            self.assertEqual(len(actual),len(audit.admission_request_audit))
            for event,row in zip(actual,audit.admission_request_audit):
                self.assertEqual({k:v for k,v in event.items() if k not in ('tick','event')},row['result'])

    def test_pure_probe_and_household_capacity_control(self):
        from dataclasses import replace
        w=IntegratedSocietyWorld(seed=0,config=IntegratedConfig(**dict(SETTINGS,horizon=1,exit_enabled=True)),regimes=REGIMES)
        p=w.living(group=0)
        p[0].age=p[1].age=1;p[2].age=3
        p[0].parents=p[1].parents=(p[2].pid,)
        home=(p[2].pid,p[0].pid,p[1].pid)
        # Fund the destination from real private food; no inventory creation.
        bank=w.societies[1];need=50-bank['bank']
        for person in w.living(group=1):
            paid=min(max(person.food-3,0),need);person.food-=paid;bank['bank']+=paid;need-=paid
        self.assertEqual(need,0)
        w.config=replace(w.config,group_capacity=len(w.living(group=1))+2);w.mechanism_config=w.config
        snapshot=deepcopy((w.people,w.groups,w.societies,w.resource_states,w.outflows,_rng_states(w)))
        quote=context(w,home,1)
        self.assertEqual(quote['household_size'],3);self.assertEqual(quote['adult_count'],1)
        self.assertEqual(quote['quote']['reason'],'capacity')
        self.assertEqual(snapshot,(w.people,w.groups,w.societies,w.resource_states,w.outflows,_rng_states(w)))
        w.config=replace(w.config,group_capacity=len(w.living(group=1))+3);w.mechanism_config=w.config
        self.assertTrue(context(w,home,1)['quote']['accepted'])
        # A conditional physical pass is not a governance pass or a preference pass.
        self.assertFalse(w.governance_funded(1))
        self.assertTrue(context(w,home,1)['quote']['accepted'])
        self.assertEqual(w.apply_migration(home,1,False)['reason'],'governance_unfunded')

    def test_retained_and_summary_reconciliation(self):
        result=evaluate()
        self.assertEqual(result,json.loads((Path(__file__).resolve().parents[1]/'validation/migration_admission_audit/report.json').read_text()))
        for case in result['cases']:
            rows=case['requests'];s=case['summary']
            self.assertEqual(sum(s['reasons'].values()),len(rows))
            self.assertEqual(sum(s['household_sizes'].values()),len(rows))
            self.assertEqual(s['accepted'],sum(r['result']['accepted'] for r in rows))
            for tick in range(1,13):
                self.assertEqual([r['sequence'] for r in rows if r['tick']==tick],list(range(sum(r['tick']==tick for r in rows))))
            for row in rows:
                if row['result']['accepted']:
                    self.assertTrue(row['before_request']['quote']['accepted'])
                    self.assertEqual(row['result']['admission'],row['before_request']['quote'])
                    self.assertEqual(row['result']['food_cost'],sum(x[1] for x in row['before_request']['payment_sources']))

    def test_invalid(self):
        for kwargs in ({'ticks':0},{'ticks':True},{'environment':'unknown'},{'seed':True}):
            with self.assertRaises(ValueError):run(**kwargs)
