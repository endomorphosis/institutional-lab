import copy
import json
import unittest

from validation.acs_origin_destination import assay as a


class OriginDestinationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panels = a.load()
        cls.blob = (a.HERE/'2025_states.dat').read_bytes()
        cls.meta = (a.HERE/'metadata_excerpt.json').read_bytes()

    def test_exact_replay_national_and_oregon(self):
        report = a.summarize(self.panels)
        self.assertEqual(a.encoded(report),(a.HERE/'report.json').read_bytes())
        self.assertEqual(report['coverage']['matched_rows'], 1632)
        total = a.AGES_TOTAL[0]
        self.assertEqual([report['years'][y]['national_interstate_movers_by_age'][total]
                          for y in a.YEARS], [7_157_607,7_025_589])
        self.assertEqual([[self.panels[y][a.OREGON][total][key] for key in
                           ('inbound','outbound','net','gross_endpoint_count')]
                          for y in a.YEARS], [[118547,112955,5592,231502],[110629,105107,5522,215736]])
        self.assertEqual([self.panels[2025][a.OREGON][total][key] for key in
                          ('inbound_source_moe_90','outbound_source_moe_90')], [8600,8507])

    def test_geography_query(self):
        dc = a.summarize(self.panels, '0400000US11')
        self.assertEqual(len(dc['years'][2024]),16)
        self.assertEqual(dc['years'][2024][a.AGES[0]],
                         self.panels[2024]['0400000US11'][a.AGES[0]])
        with self.assertRaises(ValueError):
            a.summarize(self.panels, '0400000US72')

    def test_duplicate_missing_and_corrupt_estimate_or_moe_fail_closed(self):
        ls = self.blob.splitlines(keepends=True)
        header = ls[0]
        cols = ls[1].rstrip(b'\r\n').split(b'|')
        for index in (1,2):
            bad = cols.copy()
            bad[index] = b'-666666666'
            with self.assertRaises(ValueError):
                a.records(header+b'|'.join(bad)+b'\n'+b''.join(ls[2:]), self.meta)
        for changed in (ls+[ls[1]], ls[:-1]):
            with self.assertRaises(ValueError):
                a.records(b''.join(changed), self.meta)

    def test_schema_drift_rejected(self):
        meta=json.loads(self.meta)
        meta['variables']['B07401_065E']['label'] += ' altered'
        with self.assertRaises(ValueError):
            a.records(self.blob, a.encoded(meta))

    def test_reconciliation_checks_counts_but_not_moe_equality(self):
        b=a.load_verified(a.ROOT)
        current=a.extract_panel(b[a.PRIOR_TABLE],b['B07001.json'])
        raw=a.records((a.HERE/'2024_states.dat').read_bytes(),self.meta)
        cell=raw[a.OREGON][1]
        count, margin=cell['different_county_same_state']
        cell['different_county_same_state']=(count,margin+123)
        self.assertEqual(a.paired(raw,current),self.panels[2024])
        cell['different_county_same_state']=(count+1,margin)
        with self.assertRaisesRegex(ValueError,'Stayer estimate mismatch'):
            a.paired(raw,current)
        del raw[a.OREGON]
        with self.assertRaisesRegex(ValueError,'frame incomplete'):
            a.paired(raw,current)

    def test_pooled_conservation_is_checked_separately(self):
        b=a.load_verified(a.ROOT)
        current=a.extract_panel(b[a.PRIOR_TABLE],b['B07001.json'])
        raw=a.records((a.HERE/'2024_states.dat').read_bytes(),self.meta)
        changed=copy.deepcopy(raw)
        g=changed[a.OREGON][0]
        for k in ('total','different_state'):
            g[k]=(g[k][0]+1,g[k][1])
        with self.assertRaisesRegex(ValueError,'does not reconcile nationally'):
            a.paired(changed,current)
