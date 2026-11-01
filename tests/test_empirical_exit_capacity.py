"""Software/source arithmetic checks, not causal validation or survey inference."""
from copy import deepcopy
from fractions import Fraction as F
import hashlib
import importlib.util
import itertools
import json
import os
import shutil
from pathlib import Path
import tempfile
import unittest
from institutional_lab.empirical_exit_capacity import (
    capacity_bounds, load_capacity_profile, validate_capacity_profile,
    relocation_scenario_bounds, aggregate_consistency_diagnostic, main, DEFAULT_ROOT,
    safe_output_path, REPO_ROOT,
)


class ExitCapacityTests(unittest.TestCase):
    def setUp(self):
        self.profile = load_capacity_profile()

    def test_frozen_thresholds_exact(self):
        expected = [(0,'1','1'), (100,'163/200','33/40'),
                    (400,'17/25','33/40'), (500,'17/25','139/200'),
                    (1000,'23/40','59/100'), (2000,'19/40','97/200'),
                    (5000,'0','97/200')]
        protocol = json.loads((DEFAULT_ROOT/'scenario_protocol.json').read_text())
        self.assertEqual(protocol['thresholds_usd_2024'], [r[0] for r in expected])
        for cost, lower, upper in expected:
            r = capacity_bounds(self.profile, cost)
            self.assertEqual((r['lower_share_fraction'],r['upper_share_fraction']), (lower,upper))
            self.assertEqual(r['published_percentage_sum'],99)
            self.assertFalse(r['survey_confidence_interval'])
            self.assertFalse(r['observed_migration_probability'])

    def test_independent_box_polytope_vertex_oracle(self):
        # Every vertex of box intersect sum=1 fixes at least four coordinates.
        pct = [18,13,10,10,48]
        lo,hi = [F(2*p-1,200) for p in pct],[F(2*p+1,200) for p in pct]
        vertices=[]
        for free in range(5):
            fixed=[i for i in range(5) if i!=free]
            for bits in itertools.product([0,1],repeat=4):
                v=[F(0)]*5
                for i,b in zip(fixed,bits): v[i]=[lo[i],hi[i]][b]
                v[free]=1-sum(v)
                if lo[free]<=v[free]<=hi[free]: vertices.append(v)
        self.assertTrue(vertices)
        for cost in [0,F(1,100),99,100,101,499,500,999,1000,1999,2000,2001,1000000]:
            r=capacity_bounds(self.profile,cost)
            low=min(sum((v[i] for i in r['definite_bin_indices']),F()) for v in vertices)
            high=max(sum((v[i] for i in r['possible_bin_indices']),F()) for v in vertices)
            self.assertEqual(F(r['lower_share_fraction']),low)
            self.assertEqual(F(r['upper_share_fraction']),high)

    def test_monotonicity_and_bounds(self):
        previous=(F(1),F(1))
        for cost in range(0,10001,13):
            r=capacity_bounds(self.profile,cost)
            now=F(r['lower_share_fraction']),F(r['upper_share_fraction'])
            self.assertTrue(0<=now[0]<=now[1]<=1)
            self.assertTrue(all(a<=b for a,b in zip(now,previous)))
            previous=now

    def test_negative_invalid_and_overflow_costs(self):
        for cost in [-1,F(-1,2),True,None,'500',float('nan'),float('inf'),10**400]:
            with self.subTest(cost=repr(cost)):
                with self.assertRaises(ValueError): capacity_bounds(self.profile,cost)

    def test_boundaries_open_tail_and_zero(self):
        self.assertEqual(capacity_bounds(self.profile,100)['possible_bin_indices'],[1,2,3,4])
        self.assertEqual(capacity_bounds(self.profile,2000)['definite_bin_indices'],[4])
        r=capacity_bounds(self.profile,F(2000001,1000))
        self.assertEqual(r['definite_bin_indices'],[])
        self.assertEqual(r['possible_bin_indices'],[4])
        self.assertEqual(capacity_bounds(self.profile,0)['definite_bin_indices'],list(range(5)))

    def test_profile_rejects_malformed_and_infeasible(self):
        for field,value in [('schema','wrong'),('year',True),('rounding_half_width_percentage_points','1'),('universe','')]:
            p=deepcopy(self.profile);p[field]=value
            with self.assertRaises(ValueError): validate_capacity_profile(p)
        for field,value in [('lower_usd',True),('upper_exclusive_usd',101),('published_percent',True),('published_percent',-1)]:
            p=deepcopy(self.profile);p['bins'][0][field]=value
            with self.assertRaises(ValueError): validate_capacity_profile(p)
        p=deepcopy(self.profile)
        for row in p['bins']: row['published_percent']=0
        with self.assertRaises(ValueError): validate_capacity_profile(p)
        p=deepcopy(self.profile);p['bins'].pop()
        with self.assertRaises(ValueError): validate_capacity_profile(p)

    def test_scenario_requires_transfer_and_does_not_identify_exit(self):
        for flag in [False,1,'yes',None]:
            with self.assertRaises(ValueError): relocation_scenario_bounds(self.profile,500,assume_emergency_capacity_transfers=flag)
        r=relocation_scenario_bounds(self.profile,500,assume_emergency_capacity_transfers=True)
        self.assertEqual(r['actual_exit_share_lower'],0)
        self.assertEqual(r['actual_exit_share_upper'],.695)
        self.assertFalse(r['causal_effect_identified'])

    def test_retained_source_hashes_and_reproduction(self):
        manifest=json.loads((DEFAULT_ROOT/'manifest.json').read_text())
        for name,digest in manifest['files'].items():
            self.assertEqual(hashlib.sha256((DEFAULT_ROOT/name).read_bytes()).hexdigest(),digest)
        spec=importlib.util.spec_from_file_location('v23_ingest',DEFAULT_ROOT/'ingest.py')
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        self.assertEqual(module.derive(),self.profile)
        self.assertEqual(self.profile['source_excerpt_sha256'],manifest['files']['shed2024_table22_excerpt.json'])

    def test_loader_and_cli_output_safety(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError): load_capacity_profile(Path(d)/'absent')
            output=Path(d)/'results.json'
            result=main(['--output',str(output)])
            self.assertEqual(json.loads(output.read_text()),result)
        with self.assertRaises(ValueError): main(['--output',str(DEFAULT_ROOT/'capacity_profile.json')])

    def test_aggregate_comparison_not_silent_fit(self):
        r=aggregate_consistency_diagnostic(self.profile)
        self.assertTrue(r['compatible_under_rounding'])
        self.assertEqual(r['table_only_bounds_fraction'],['17/25','139/200'])
        self.assertEqual(r['category_sum_minus_published_aggregate_percentage_points'],-1)
        self.assertFalse(r['used_to_fit_or_tighten_bounds'])
        self.assertFalse(r['independent_validation'])

    def test_output_policy_protects_sources_and_existing_external_files(self):
        for path in [REPO_ROOT/'institutional_lab/empirical_exit_capacity.py',
                     REPO_ROOT/'docs/test.md', DEFAULT_ROOT/'manifest.json',
                     REPO_ROOT/'empirical/v22/calibration.json']:
            with self.assertRaises(ValueError): safe_output_path(path)
        with tempfile.TemporaryDirectory() as d:
            d=Path(d);existing=d/'existing.json';existing.write_text('protected')
            with self.assertRaises(ValueError): main(['--output',str(existing)])
            self.assertEqual(existing.read_text(),'protected')
            link=d/'link.json';link.symlink_to(DEFAULT_ROOT/'capacity_profile.json')
            with self.assertRaises(ValueError): main(['--output',str(link)])
            with self.assertRaises(ValueError): safe_output_path(d/'new.json',data_root=d)
        self.assertEqual(safe_output_path(REPO_ROOT/'validation/empirical_exit_capacity/threshold_assay.json'),
                         REPO_ROOT/'validation/empirical_exit_capacity/threshold_assay.json')

    def test_atomic_report_replace_preserves_hardlinked_original(self):
        (REPO_ROOT/'runs').mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=REPO_ROOT/'runs') as d, tempfile.TemporaryDirectory(dir=REPO_ROOT) as external:
            original=Path(external)/'original.json';original.write_text('source stays unchanged')
            destination=Path(d)/'report.json';os.link(original,destination)
            main(['--output',str(destination)])
            self.assertEqual(original.read_text(),'source stays unchanged')
            self.assertEqual(json.loads(destination.read_text())['schema'],'institutional-lab/exit-capacity-assay/v1')
            self.assertEqual(list(Path(d).glob('*.tmp')),[])

    def test_cli_provenance_failure_creates_no_output(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'source';shutil.copytree(DEFAULT_ROOT,root)
            path=root/'capacity_profile.json'
            profile=json.loads(path.read_text());profile['units']='tampered'
            path.write_text(json.dumps(profile))
            output=Path(d)/'not-created'/'result.json'
            before={p.name:p.read_bytes() for p in root.iterdir() if p.is_file()}
            with self.assertRaisesRegex(ValueError,'hash mismatch'):
                main(['--data-root',str(root),'--output',str(output)])
            self.assertFalse(output.parent.exists())
            self.assertEqual(before,{p.name:p.read_bytes() for p in root.iterdir() if p.is_file()})

    def test_cli_never_executes_data_root_verifier(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'source';shutil.copytree(DEFAULT_ROOT,root)
            marker=Path(d)/'EXECUTED'
            (root/'ingest.py').write_text('from pathlib import Path; Path('+repr(str(marker))+').touch()')
            with self.assertRaisesRegex(ValueError,'hash mismatch'):
                main(['--data-root',str(root),'--output',str(Path(d)/'out.json')])
            self.assertFalse(marker.exists())

    def test_profile_and_results_detached(self):
        copy=validate_capacity_profile(self.profile)
        copy['bins'][0]['published_percent']=0
        self.assertEqual(self.profile['bins'][0]['published_percent'],18)
        before=deepcopy(self.profile)
        capacity_bounds(self.profile,500)
        self.assertEqual(self.profile,before)


if __name__=='__main__': unittest.main()
