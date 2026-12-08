from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import tempfile
import unittest

from validation.plebiscite_agenda.assay import build, render, supports, verify_witness
from validation.plebiscite_agenda.source_replay import verify


HERE = Path(__file__).resolve().parents[1]
DATA = HERE/"validation"/"plebiscite_agenda"
PAPER = HERE.parent/"olken-plebiscite.pdf"


class PlebisciteAgendaTests(unittest.TestCase):
    def test_exact_report_retains_both_supports(self):
        actual = render()
        self.assertEqual(actual, (DATA/"report.json").read_bytes())
        d = json.loads(actual)
        self.assertEqual(d["empirical_row_counts"],[384,192,192,306,159,147])
        self.assertEqual(d["excluded_type_rows"],[33,45])
        self.assertEqual([len(x["feasible_sign_triples"]) for x in d["results"]],[591,397])
        self.assertEqual(d["conditional_matched_groups"],48)

    def test_endpoint_witnesses_sum_to_exact_margins(self):
        for cap,narrower,balance in ((3,(4,39),(-18,30)),(2,(6,36),(-8,24))):
            d = json.loads(render())["results"][3-cap]
            for label, ext in (("women_narrower",narrower),("narrower_minus_wider",balance)):
                endpoints = d["bounds"][label]
                self.assertEqual(tuple(endpoints[k]["value"] for k in ("minimum","maximum")),ext)
            for pair in d["bounds"].values():
                for x in pair.values():
                    verify_witness(x["witness"],48,cap,33,45,tuple(x["triple"]))

    def test_matches_literal_exhaustive_small_cases(self):
        for n, cap in product((1,2,3),(1,2,3)):
            counts = defaultdict(set)
            pairs = list(product(range(cap+1),repeat=2))
            for seq in product(pairs,repeat=n):
                g=sum(x for x,_ in seq)
                w=sum(y for _,y in seq)
                counts[g,w].add(tuple(sum((y>x,y==x,y<x)[j] for x,y in seq) for j in range(3)))
            for (g,w), triples in counts.items():
                self.assertEqual(set(supports(n,cap,g,w)),triples)

    def test_wrong_pool_or_missing_rows_rejected(self):
        source = json.loads((DATA/"source.json").read_bytes())
        for counts in ([385,192,192,306,159,147],[384,192,192,306,159,148],[384,192,191,306,159,147]):
            with self.assertRaises(ValueError):
                build(dict(source,observation_counts=counts))
        with self.assertRaises(ValueError):
            supports(48,2,97,45)

    def test_transcription_and_source_guard(self):
        source = json.loads((DATA/"source.json").read_bytes())
        with tempfile.TemporaryDirectory() as path:
            invalid=Path(path)/"wrong.pdf"
            invalid.write_bytes(b"not the registered PDF")
            with self.assertRaisesRegex(ValueError,"unexpected source"):
                verify(invalid,source)
        if not PAPER.exists():
            self.skipTest("optional published Olken source PDF not staged")
        self.assertEqual(verify(PAPER,source)["Observations"],source["observation_counts"])
