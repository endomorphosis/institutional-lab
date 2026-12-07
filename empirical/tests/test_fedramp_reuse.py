import json
from pathlib import Path
import tempfile
import unittest

from empirical.fedramp_reuse import report as m


class FedrampReuseTests(unittest.TestCase):
    def test_fedramp_reuse_exact_vs_date(self):
        ref=m.instant('2026-12-07T05:02:54.506Z')
        self.assertEqual(m.classify('2026-12-07T05:02:54.505Z',ref),'earlier')
        self.assertEqual(m.classify('2026-12-07T05:02:54.505Z',ref,True),'at_or_after')
        self.assertEqual(m.classify('2026-12-07T00:02:54.506-05:00',ref),'at_or_after')
        self.assertEqual(m.classify('',ref),'blank')
        with self.assertRaises(ValueError):
            m.classify('2026-12-07',ref)

    def test_fedramp_reuse_group_masks_and_bounds(self):
        data=[('A','1','blank'),('A','1','earlier'),('A','1','earlier'),
              ('A','2','at_or_after'),('A','2','blank'),('B','2','earlier')]
        self.assertEqual(m.group(data),dict(pairs=3,
            classes={'earlier+blank':1,'at_or_after+blank':1,'earlier':1},
            timestamp_witness_bounds=[1,2]))
        self.assertEqual(m.group([])['timestamp_witness_bounds'],[0,0])

    def test_fedramp_reuse_only_mapped_to_parent(self):
        ref='2026-01-01T00:00:00Z'
        agency={'metadata':{'total_entries':2},'data':{'agencies':[
            {'id':'a','parent_agency_id':'p'},{'id':'b','parent_agency_id':'p'}]}}
        def r(i,a,active=True,reuse=True):
            return dict(uuid=str(i),product_id='x',agency_id=a,is_active=active,
                        is_reuse=reuse,exp_date='')
        ato={'metadata':{'total_entries':5,'export_timestamp':ref},'data':{'atos':[
            r(0,'a'),r(1,'b'),r(2,''),r(3,'a',False),r(4,'b',reuse=False)]}}
        out=m.summarize(ato,agency)
        self.assertEqual(out['counts']['active_reuse_rows'],3)
        self.assertEqual(out['counts']['unmapped_agency_rows'],1)
        self.assertEqual(tuple(out['groups'][k]['pairs'] for k in ('literal','nonblank','parent')),(3,2,1))
        ato['data']['atos'][0]['is_active']=1
        with self.assertRaises(ValueError):
            m.summarize(ato,agency)

    def test_fedramp_reuse_invalid_keys(self):
        for keys in (['a','a'],[''],[None]):
            with self.assertRaises(ValueError):
                m.unique([dict(key=k) for k in keys],'key')

    def test_fedramp_reuse_archive_pin(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/'fixture.json'
            p.write_text('{}')
            with self.assertRaises(ValueError):
                m.check_sources(p,'ato')

    def test_fedramp_reuse_pinned_aggregate(self):
        d=json.loads((m.HERE/'report.json').read_bytes())
        self.assertEqual(d['design_sha256'],m.DESIGN)
        self.assertEqual((d['counts']['all_rows'],d['counts']['active_reuse_rows']),(6120,2900))
        self.assertEqual(d['expiration']['exact'],dict(earlier=331,at_or_after=886,blank=1683))
        self.assertEqual(d['groups']['literal']['timestamp_witness_bounds'],[821,2393])
        self.assertEqual(d['groups']['parent']['timestamp_witness_bounds'],[695,1869])

    def test_fedramp_reuse_raw_if_supplied(self):
        source=Path(__file__).resolve().parents[3]/'source'
        ato,agency=(source/f'fedramp-{x}.json' for x in ('atos','agencies'))
        if not (ato.exists() and agency.exists()):
            self.skipTest('optional verified FedRAMP JSONs not installed')
        self.assertEqual(m.render(ato,agency), (m.HERE/'report.json').read_text(encoding='utf8'))
