"""Official observed-source checks and explicitly synthetic corruption tests."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from empirical.residential_mobility.ingest import ROOT, extract, fetch, load_verified, profile, serialize


class ResidentialMobilityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.blobs=load_verified(ROOT)
        cls.data=cls.blobs['acsdt1y2024-b07001.dat']
        cls.meta=cls.blobs['B07001.json']
        cls.rows=extract(cls.data,cls.meta)

    def test_observed_totals_and_moes(self):
        self.assertEqual(len(self.rows),96)
        self.assertEqual([self.rows[g*16]['estimate'] for g in range(6)],[336636468,297038514,19924391,9963763,7157607,2552193])
        self.assertEqual([self.rows[g*16]['moe_90'] for g in range(6)],[32733,210231,155113,84488,75154,45595])

    def test_age_coverage(self):
        self.assertEqual(self.rows[1]['age'],'1 to 4 years')
        self.assertEqual(self.rows[15]['age'],'75 years and over')
        self.assertEqual(len({r['age'] for r in self.rows}),16)

    def test_reproduction(self):
        self.assertEqual((ROOT/'profile.json').read_bytes(),serialize(profile(self.rows)))

    def test_scope_definitions(self):
        p=profile(self.rows)
        self.assertIn('Puerto Rico',p['category_definitions']['from_abroad'])
        self.assertIn('U.S. Island Area',p['category_definitions']['from_abroad'])
        self.assertIn('returned',p['category_definitions']['same_house'])
        self.assertIn('group-quarters',p['coverage_notes'])
        self.assertEqual(p['definition_source']['pages'],[132,133])

    def test_shares(self):
        for s in profile(self.rows)['summaries']:
            self.assertAlmostEqual(sum(s['shares'].values()),1)
            self.assertAlmostEqual(s['any_move_share'],1-s['shares']['same_house'])
        s=profile(self.rows)['summaries'][0]
        self.assertAlmostEqual(s['any_move_share'],39597954/336636468)
        self.assertAlmostEqual(s['shares']['different_state'],7157607/336636468)

    def corrupted(self,value):
        lines=self.data.decode().splitlines()
        cells=lines[1].split('|'); cells[1]=value; lines[1]='|'.join(cells)
        return '\n'.join(lines).encode()

    def test_sentinel_missing_fractional_negative(self):
        for value in ('-666666666','','336636468.0','NaN'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                extract(self.corrupted(value),self.meta)

    def test_incoherent_sum_rejected(self):
        with self.assertRaisesRegex(ValueError,'sum'):
            extract(self.corrupted('336636469'),self.meta)

    def test_missing_or_duplicate_geography(self):
        lines=self.data.decode().splitlines()
        for data in ('\n'.join([lines[0]]+lines[2:]),'\n'.join(lines+[lines[1]])):
            with self.assertRaisesRegex(ValueError,'exactly one'):
                extract(data.encode(),self.meta)

    def test_malformed_row(self):
        lines=self.data.decode().splitlines(); lines[1]+='|unexpected'
        with self.assertRaisesRegex(ValueError,'Malformed'):
            extract('\n'.join(lines).encode(),self.meta)

    def test_metadata_drift(self):
        metadata=json.loads(self.meta)
        metadata['variables']['B07001_065E']['label']='Exit caused by taxes'
        with self.assertRaisesRegex(ValueError,'Metadata'):
            extract(self.data,json.dumps(metadata).encode())

    def test_integrity_rejection(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory); (root/'raw').mkdir()
            (root/'manifest.json').write_bytes((ROOT/'manifest.json').read_bytes())
            for name,blob in self.blobs.items():
                (root/'raw'/name).write_bytes(blob+b'corruption')
            with self.assertRaisesRegex(ValueError,'integrity'):
                load_verified(root)

    def test_fetch_failure_no_fabricated_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'fresh'
            with patch('urllib.request.urlopen',side_effect=OSError('offline')):
                with self.assertRaisesRegex(OSError,'offline'):
                    fetch(root)
            self.assertFalse(root.exists())

    def test_fetch_will_not_overwrite(self):
        with self.assertRaisesRegex(ValueError,'already contains'):
            fetch(ROOT)


if __name__=='__main__':
    unittest.main()
