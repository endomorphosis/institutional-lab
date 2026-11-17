"""Synthetic tests for hash/parse byte identity, not source authentication."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from empirical.analyze import FIELDS, ingest


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.csv = Path(self.temp.name)/'synthetic.csv'
        self.manifest = Path(self.temp.name)/'manifest.json'
        self.original = (','.join(FIELDS)+'\nSynthetic,2000,A,0.5,100,70,0\n').encode()
        self.replacement = self.original.replace(b',100,', b',999,')
        self.write(self.original)

    def write(self, raw):
        self.csv.write_bytes(raw)
        self.manifest.write_text(json.dumps(dict(
            source_url='https://example.invalid/synthetic', dataset_version='test-only',
            data_kind='synthetic_test_fixture', sha256=hashlib.sha256(raw).hexdigest(),
            variable_mapping={k:'synthetic '+k for k in FIELDS})))

    def test_path_replacement_after_read_cannot_change_parsed_values(self):
        original_read = Path.read_bytes
        reads = []
        def replace_after_read(path):
            raw = original_read(path)
            if path == self.csv:
                reads.append(raw)
                path.write_bytes(self.replacement)
            return raw
        with patch.object(Path, 'read_bytes', replace_after_read):
            rows, manifest = ingest(self.csv, self.manifest)
        self.assertEqual(reads, [self.original])
        self.assertEqual(rows[0]['gdp_per_capita'], 100)
        self.assertEqual(self.csv.read_bytes(), self.replacement)
        self.assertEqual(manifest['sha256'], hashlib.sha256(self.original).hexdigest())

    def test_removal_after_read_does_not_require_second_read(self):
        original_read = Path.read_bytes
        def remove_after_read(path):
            raw = original_read(path)
            if path == self.csv:
                path.unlink()
            return raw
        with patch.object(Path, 'read_bytes', remove_after_read):
            rows, _ = ingest(self.csv, self.manifest)
        self.assertEqual(rows[0]['gdp_per_capita'], 100)

    def test_bom_crlf_and_quoted_newline_preserved(self):
        raw = ('\ufeff'+','.join(FIELDS)+'\r\n"Synthetic\r\nCountry",2000,"A,B",0.5,100,70,0\r\n').encode()
        self.write(raw)
        rows, _ = ingest(self.csv, self.manifest)
        self.assertEqual(rows[0]['country'], 'Synthetic\r\nCountry')
        self.assertEqual(rows[0]['institution'], 'A,B')

    def test_invalid_utf8_rejected_after_matching_hash(self):
        self.write(self.original.replace(b'Synthetic', b'\xff'))
        with self.assertRaises(UnicodeDecodeError):
            ingest(self.csv, self.manifest)

    def test_modified_bytes_before_read_still_fail_hash(self):
        self.csv.write_bytes(self.replacement)
        with self.assertRaisesRegex(ValueError, 'SHA-256 mismatch'):
            ingest(self.csv, self.manifest)
