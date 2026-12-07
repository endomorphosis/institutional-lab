import importlib.util
import itertools
import json
from pathlib import Path
import tempfile
import unittest

HOME=Path(__file__).resolve().parents[1]/'fdic_bid_comparability'
SPEC=importlib.util.spec_from_file_location('fdic_bid_comparability_replay',HOME/'replay.py')
M=importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(M)

class FdicBidComparabilityTests(unittest.TestCase):
    def test_exact_frozen_projection(self):
        actual=M.report()
        self.assertEqual(actual,json.loads((HOME/'report.json').read_text(encoding='utf-8')))
        self.assertEqual(len(actual['scopes']['all_pa']['rows']),10)

    def test_compare_missing_percent_and_nominal(self):
        obj=M.report()['scopes']
        x=obj['all_pa']
        self.assertEqual(len(x['lower_nominal']),6)
        self.assertEqual(x['lower_percent'],['O06','O07'])
        self.assertEqual(x['no_single_published_percent'],['O09'])
        self.assertEqual(len(obj['all_deposits_label']['lower_nominal']),4)

    def test_public_masks_keep_unlike_terms_apart(self):
        obj=M.report()['scopes']
        self.assertEqual(obj['same_printed_single_assets']['rows'],['W','O04'])
        self.assertEqual(obj['same_printed_terms']['rows'],['W','O02'])
        self.assertEqual(obj['same_printed_single_assets']['tie_relative_offset_m'],{'O04':-2600})
        self.assertEqual(obj['same_printed_terms']['tie_relative_offset_m'],{'O02':-2900})

    def test_tie_is_not_strict_lower(self):
        for gap in (2600,2900):
            eq=M.sensitivity({'r':gap},gap)
            self.assertEqual(eq['tie_possible'],['r'])
            self.assertEqual(eq['possibly_strictly_lower'],[])
            self.assertEqual(M.sensitivity({'r':gap},gap+1)['worst_strict_rank'],2)

    def test_endpoints_exhaustive_on_small_integer_frames(self):
        for b in range(3):
            values=range(-b,b+1)
            for x,y in itertools.product(range(-3,4),repeat=2):
                k=M.sensitivity({'x':x,'y':y},b)
                ranks=[1+(x+a<0)+(y+d<0) for a,d in itertools.product(values,repeat=2)]
                self.assertEqual((k['best_strict_rank'],k['worst_strict_rank']),(min(ranks),max(ranks)))

    def test_parser_refuses_ambiguous_winner(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'rows.csv'
            p.write_text((HOME/'rows.csv').read_text(encoding='utf-8').replace('O01,N,','O01,Y,'))
            with self.assertRaises(ValueError):
                M.observations(p)
        with self.assertRaises(ValueError):
            M.sensitivity({},-1)
