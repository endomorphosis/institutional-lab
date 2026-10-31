"""Offline source intake checks; these do not validate a whole human model."""
import csv
from decimal import Decimal
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]/'empirical/v20'
SPEC=importlib.util.spec_from_file_location('v20_source_data_tests',ROOT/'source_data.py')
source=importlib.util.module_from_spec(SPEC); SPEC.loader.exec_module(source)

class SourceIntakeTests(unittest.TestCase):
    def test_manifest_hashes_and_reextraction(self):
        manifest=source.verify_sources()
        result=source.extract_all()
        for entry in manifest['sources']+manifest['normalized']:
            raw=(ROOT/entry['filename']).read_bytes()
            self.assertEqual(len(raw),entry['bytes'])
            self.assertEqual(hashlib.sha256(raw).hexdigest(),entry['sha256'])
        self.assertEqual(set(result),{'population_age_sex.csv','mortality_age_sex.csv','fertility_rates.csv'})

    def test_normalized_row_counts(self):
        for filename,count in [('population_age_sex.csv',404),('mortality_age_sex.csv',404),('fertility_rates.csv',16)]:
            with self.subTest(filename=filename):
                self.assertEqual(len(list(csv.DictReader(io.StringIO((ROOT/filename).read_text())))),count)

    def test_census_age_sex_totals(self):
        raw=list(csv.DictReader(io.StringIO((ROOT/'sources/census_v2024_age_sex.csv').read_text())))
        self.assertEqual(len(raw),306)
        for year in (2023,2024):
            rows=source.load_population(year)
            totals={r['SEX']:int(r[f'POPESTIMATE{year}']) for r in raw if r['AGE']=='999'}
            for code,sex in [('1','male'),('2','female')]:
                self.assertEqual(sum(r['population'] for r in rows if r['sex']==sex),totals[code])
            self.assertEqual(totals['1']+totals['2'],totals['0'])
            for age in range(101):
                bysex={r['SEX']:int(r[f'POPESTIMATE{year}']) for r in raw if int(r['AGE'])==age}
                self.assertEqual(bysex['1']+bysex['2'],bysex['0'])
        self.assertEqual(sum(r['population'] for r in source.load_population(2024)),340110988)

    def test_exclusive_endpoints_and_open_tail(self):
        for loader in (source.load_population,source.load_mortality):
            for year in (2023,2024):
                for sex in ('male','female'):
                    rows=[r for r in loader(year) if r['sex']==sex]
                    self.assertEqual([r['age_start'] for r in rows],list(range(101)))
                    for r in rows[:-1]:
                        self.assertEqual(r['age_end'],r['age_start']+1)
                        self.assertIs(r['open_ended'],False)
                    self.assertIsNone(rows[-1]['age_end'])
                    self.assertIs(rows[-1]['open_ended'],True)
        for year in (2023,2024):
            for r in source.load_mortality(year):
                self.assertTrue(Decimal(0)<=Decimal(r['qx'])<=Decimal(1))
                if r['open_ended']: self.assertEqual(Decimal(r['qx']),1)

    def test_mortality_accounting_storage_tolerances(self):
        for year in (2023,2024):
            for sex in ('male','female'):
                rows=[r for r in source.load_mortality(year) if r['sex']==sex]
                self.assertEqual(Decimal(rows[0]['lx']),100000)
                for i,r in enumerate(rows):
                    q,l,d,L,T,e=(Decimal(r[k]) for k in ('qx','lx','dx','Lx','Tx','ex'))
                    self.assertLessEqual(abs(d-l*q),Decimal('.01'))
                    self.assertLessEqual(abs(e-T/l),Decimal('.00002'))
                    if i<100:
                        self.assertLessEqual(abs(Decimal(rows[i+1]['lx'])-(l-d)),Decimal('.02'))
                        self.assertLessEqual(abs(Decimal(rows[i+1]['Tx'])-(T-L)),1)

    def test_fertility_boundary_coverage_and_no_unobserved_age_claims(self):
        rows=source.load_fertility()
        for year in (2024,2025):
            bins=[r for r in rows if r['year']==year]
            self.assertEqual([(r['age_start'],r['age_end']) for r in bins],[(a,a+4) for a in range(10,50,5)])
            self.assertEqual([a for r in bins for a in range(r['age_start'],r['age_end']+1)],list(range(10,50)))
        definition=source.verify_sources()['definitions']['fertility']
        self.assertIn('women45+',definition)
        self.assertIn('does not state a special under-10 numerator convention',definition)
        self.assertIn('no under-10 exclusion or zero-birth observation is inferred',definition)

    def test_birth_sex_ratio_manual_provenance(self):
        ratio=source.verify_sources()['birth_sex_ratio']
        self.assertEqual(ratio['male_births_per_1000_female_births'],1045)
        self.assertTrue(ratio['rounded_source'])
        self.assertIn('Table A',ratio['location'])
        self.assertIn('footnote5',ratio['location'])
        self.assertIn('Manual',ratio['transcription'])
        self.assertIn('not programmatically re-extracted',ratio['reproducibility'])
        self.assertEqual(source.newborn_female_fraction(),Decimal(1000)/2045)
        self.assertIn('Not exact sex-specific birth counts',source.verify_sources()['definitions']['newborn_sex_split'])

    def mutate_manifest(self,mutate):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'v20';shutil.copytree(ROOT,root)
            manifest=json.loads((root/'source_manifest.json').read_text()); mutate(manifest,root)
            (root/'source_manifest.json').write_text(json.dumps(manifest))
            with self.assertRaises(ValueError): source.verify_sources(root)

    def test_reject_absolute_traversal_and_noncanonical_paths(self):
        for name in ('/tmp/outside','../outside','sources/../../outside','sources/./file','sources//file','sources\\file',''):
            with self.subTest(name=name):
                self.mutate_manifest(lambda m,r:m['sources'][0].update(filename=name))

    def test_reject_symlink_escape(self):
        def mutate(m,root):
            outside=root.parent/'outside';outside.write_bytes(b'not a source')
            (root/'escape').symlink_to(outside)
            m['sources'][0]['filename']='escape'
        self.mutate_manifest(mutate)

    def test_reject_bad_sizes_and_hashes(self):
        for size in (True,False,-1,1.5,'10',None):
            with self.subTest(size=size): self.mutate_manifest(lambda m,r:m['sources'][0].update(bytes=size))
        for digest in ('x'*64,'a'*63,'A'*64,False,None):
            with self.subTest(digest=digest): self.mutate_manifest(lambda m,r:m['sources'][0].update(sha256=digest))

    def test_reject_duplicates_missing_entries_and_changed_bytes(self):
        self.mutate_manifest(lambda m,r:m['sources'].append(m['sources'][0].copy()))
        self.mutate_manifest(lambda m,r:m.update(normalized=[]))
        self.mutate_manifest(lambda m,r:(r/m['sources'][0]['filename']).write_bytes(b'changed'))

    def test_normalized_hash_and_content_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'v20';shutil.copytree(ROOT,root)
            (root/'fertility_rates.csv').write_text('wrong bytes')
            with self.assertRaises(ValueError): source.extract_all(root)
            manifest=json.loads((root/'source_manifest.json').read_text())
            manifest['normalized'][0]['sha256']='0'*64
            (root/'source_manifest.json').write_text(json.dumps(manifest))
            with self.assertRaises(ValueError): source.extract_all(root)

if __name__=='__main__': unittest.main()
