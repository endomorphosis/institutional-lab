"""Read-once target inputs, not an atomic multi-file filesystem transaction."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest.mock import patch
from empirical.pums_mobility import pilot, age_profile, transfer, training_variability, decomposition


class PumsSnapshotTests(unittest.TestCase):
    def test_public_evaluators_read_each_target_file_once(self):
        original_open = Path.open
        target = pilot.ROOT.resolve()
        for module, folder in ((pilot, 'pums_mobility_dc'),
                               (age_profile, 'pums_mobility_dc_age'),
                               (transfer, 'pums_mobility_transfer'),
                               (training_variability, 'pums_mobility_training_variability'),
                               (decomposition, 'pums_mobility_decomposition')):
            with self.subTest(module=module.__name__):
                counts = Counter()
                def read_once(path, *args, **kwargs):
                    if path.resolve().parent == target:
                        counts[path.name] += 1
                        # A second read could see replacement bytes. Reject it.
                        if counts[path.name] > 1:
                            raise AssertionError('Repeated target read: '+path.name)
                    return original_open(path, *args, **kwargs)
                with patch.object(Path, 'open', read_once):
                    result = module.evaluate()
                expected = {'manifest.json', 'aggregates.json', 'verification_dc.csv'}
                if module is not pilot:
                    expected |= {'age_manifest.json', 'age_aggregates.json'}
                self.assertEqual(counts, Counter({name: 1 for name in expected}))
                retained = target.parents[1]/'validation'/folder/'report.json'
                self.assertEqual(result, json.loads(retained.read_text()))

    def test_report_building_never_reopens_loaded_inputs(self):
        for module in (pilot, age_profile):
            inputs = module.load_inputs()
            expected = module.report_from_inputs(inputs)
            with patch.object(Path, 'open', side_effect=AssertionError('File replaced after load')):
                self.assertEqual(module.report_from_inputs(inputs), expected)

    def test_dependents_score_the_validated_snapshot_after_files_disappear(self):
        original_report = age_profile.report_from_inputs
        for module in (transfer, training_variability, decomposition):
            expected = module.evaluate()
            with tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)/'target'
                shutil.copytree(pilot.ROOT, root)
                def remove_after_load(inputs):
                    result = original_report(inputs)
                    shutil.rmtree(root)
                    return result
                with patch.object(age_profile, 'report_from_inputs', remove_after_load):
                    self.assertEqual(module.evaluate(target_root=root), expected)

    def test_hash_and_structural_reconciliation_still_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)/'target'
            shutil.copytree(pilot.ROOT, root)
            path = root/'age_aggregates.json'
            data = json.loads(path.read_text())
            first = data['groups'][age_profile.AGES[0]]
            first['numerator'][0] += 1
            raw = pilot.encode(data)
            path.write_bytes(raw)
            with self.assertRaisesRegex(ValueError, 'integrity'):
                age_profile.load_inputs(root)
            manifest_path = root/'age_manifest.json'
            manifest = json.loads(manifest_path.read_text())
            manifest['normalized']['age_aggregates.json'].update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, 'partition'):
                age_profile.load_inputs(root)
            first['numerator'].pop()
            raw = pilot.encode(data)
            path.write_bytes(raw)
            manifest['normalized']['age_aggregates.json'].update(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
            manifest_path.write_text(json.dumps(manifest))
            with self.assertRaisesRegex(ValueError, 'shape'):
                age_profile.load_inputs(root)
