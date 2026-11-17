import copy
from datetime import date
from itertools import product
import json
import unittest
from empirical.residential_mobility import observe as o, dwelling_consistency as d, roster_bounds as r
from empirical.tests.test_endpoint_bounds import A,B,C,D,X,pair,resident


class DwellingConsistencyTests(unittest.TestCase):
    def test_shared_dwelling_fills_current_membership_and_prior_category(self):
        prior=[resident('fixed',A),resident('unknown',o.Residence(None,'a'))]
        current=[resident('fixed',A),resident('unknown',o.Residence(None,'a'))]
        inputs=pair(prior,current);before=copy.deepcopy(inputs)
        report=d.evaluate(*inputs)
        self.assertEqual(inputs,before)
        self.assertEqual(report['supplied_metadata_bounds']['cohort_size']['minimum'],1)
        resolved=report['propagated_metadata_bounds']
        self.assertEqual(resolved['cohort_size']['minimum'],2)
        self.assertEqual(resolved['cohort_size']['maximum'],2)
        self.assertEqual(resolved['changed_residence_share_bounds'],{'lower_share_exact':'0','upper_share_exact':'0'})
        for wave in ('previous','current'):
            self.assertEqual(report['propagation'][wave],{'filled_records':1,'filled_fields':{'region':1,'state':1,'county':1}})
        self.assertEqual(report['supplied_metadata_bounds'],r.bounds(*inputs))

    def test_cross_wave_facts_and_idempotence(self):
        original=pair([resident('p',o.Residence(o.DOMESTIC,'a'))],[resident('p',A)])
        resolved,counts=d._resolve_pair(*original)
        self.assertEqual(resolved[0].residents[0].residence,A)
        again,zeros=d._resolve_pair(*resolved)
        self.assertEqual(again,resolved)
        self.assertTrue(all(x['filled_records']==0 for x in zeros))
        self.assertEqual(counts[0]['filled_fields'],{'region':0,'state':1,'county':1})

    def test_no_propagation_without_exact_dwelling_key(self):
        original=pair([resident('donor',A),resident('p',o.Residence(None))],
                      [resident('donor',A),resident('p',o.Residence(None))])
        report=d.evaluate(*original)
        self.assertEqual(report['supplied_metadata_bounds'],report['propagated_metadata_bounds'])
        self.assertTrue(all(x['filled_records']==0 for x in report['propagation'].values()))

    def test_does_not_fill_unknown_ages_or_assume_same_county_names_same_state(self):
        original=pair([resident('p',o.Residence(o.DOMESTIC,'a','c1','s1'),birth=None),
                       resident('q',o.Residence(o.DOMESTIC,'z','c1','s2'))],
                      [resident('p',o.Residence(o.DOMESTIC,'a'),birth=None),
                       resident('q',o.Residence(o.DOMESTIC,'z','c1','s2'))])
        resolved,_=d._resolve_pair(*original)
        self.assertIsNone(resolved[1].residents[0].birth_date)
        self.assertEqual(resolved[1].residents[0].residence.state,'s1')
        self.assertEqual(d.evaluate(*original)['propagated_metadata_bounds']['optional_members']['unknown_age_only'],1)

    def test_contradictory_facts_rejected_not_overwritten(self):
        original=pair([resident('p',A)],[resident('p',o.Residence(o.DOMESTIC,'a','c1','s2'))])
        with self.assertRaisesRegex(ValueError,'geography'):d.evaluate(*original)

    def test_abroad_resolution_can_remove_all_possible_members(self):
        original=pair([resident('p',X)],[resident('p',o.Residence(None,'x'))])
        result=d.evaluate(*original)
        self.assertTrue(result['supplied_metadata_bounds']['cohort_size']['nonempty_completion_possible'])
        self.assertFalse(result['propagated_metadata_bounds']['cohort_size']['nonempty_completion_possible'])
        self.assertIsNone(result['propagated_metadata_bounds']['changed_residence_share_bounds']['lower_share_exact'])

    def test_all_field_erasures_recover_existing_facts_and_preserve_bounds(self):
        # A donor with the identical dwelling ID supplies only the recorded facts.
        for endpoint in (A,B,C,D):
            for mask in product((False,True),repeat=3):
                partial=o.Residence(o.DOMESTIC,endpoint.dwelling if mask[0] else None,
                                    endpoint.county if mask[1] else None,endpoint.state if mask[2] else None)
                original=pair([resident('p',A),resident('donor',endpoint)],
                              [resident('p',partial),resident('donor',endpoint)])
                result=d.evaluate(*original)
                resolved,_=d._resolve_pair(*original)
                if partial.dwelling is not None:self.assertEqual(resolved[1].residents[0].residence,endpoint)
                self.assertEqual(result['propagated_metadata_bounds'],r.bounds(*resolved))

    def test_only_aggregate_data_returned(self):
        inputs=pair([resident('unique-person-secret',A)],[resident('unique-person-secret',o.Residence(o.DOMESTIC,'a'))])
        result=d.evaluate(*inputs)
        self.assertNotIn('unique-person-secret',json.dumps(result))
        self.assertNotIn('evaluator_payload',result)
