from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
import unittest
from unittest.mock import patch

from validation.fiscal_channel_exit_prospective import storage_probe as probe


class FiscalStorageProbeTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.parent = Path(folder.name)
        self.open_dir = lambda: os.open(self.parent, os.O_RDONLY | os.O_DIRECTORY)
        self.fd = self.open_dir()
        self.addCleanup(os.close, self.fd)
        self.id = "a0" * 16
        self.file = self.parent / (probe.PREFIX + self.id)

    def test_fresh_handle_exact_receipt_and_no_content_changes_on_check(self):
        digest = probe._prepare_at(self.fd, self.parent, self.id)
        before = self.file.read_bytes()
        self.assertEqual(sha256(before).hexdigest(), digest)
        self.assertEqual(self.file.stat().st_mode & 0o177, 0)
        fd = self.open_dir()
        try:
            probe._check_at(fd, self.parent, self.id, digest)
        finally:
            os.close(fd)
        self.assertEqual(self.file.read_bytes(), before)
        with self.assertRaisesRegex(ValueError, "do not match"):
            probe._check_at(self.fd, self.parent, self.id, "0" * 64)

    def test_concurrent_prepare_refuses_duplicate_key(self):
        barrier = Barrier(2)
        def contender():
            barrier.wait()
            try:
                return probe._prepare_at(self.fd, self.parent, self.id)
            except FileExistsError:
                return None
        with ThreadPoolExecutor(2) as pool:
            results = [pool.submit(contender) for _ in range(2)]
            winners = [r.result() for r in results]
        self.assertEqual(winners.count(None), 1)
        probe._check_at(self.fd, self.parent, self.id, next(w for w in winners if w))

    def test_sync_failure_leaves_file_without_receipt_and_does_not_overwrite(self):
        with patch.object(probe.os, "fsync", side_effect=OSError("sync failed")):
            with self.assertRaisesRegex(OSError, "sync failed"):
                probe._prepare_at(self.fd, self.parent, self.id)
        before = self.file.read_bytes()
        with self.assertRaises(FileExistsError):
            probe._prepare_at(self.fd, self.parent, self.id)
        self.assertEqual(self.file.read_bytes(), before)

    def test_refuses_truncation_missing_or_copied_receipt(self):
        digest = probe._prepare_at(self.fd, self.parent, self.id)
        with self.assertRaisesRegex(ValueError, "do not match|expected size"):
            probe._check_at(self.fd, self.parent / "different", self.id, digest)
        self.file.write_bytes(self.file.read_bytes()[:-1])
        with self.assertRaisesRegex(ValueError, "expected size"):
            probe._check_at(self.fd, self.parent, self.id, digest)
        self.file.unlink()
        with self.assertRaises(FileNotFoundError):
            probe._check_at(self.fd, self.parent, self.id, digest)
        self.assertFalse(self.file.exists())

    def test_refuses_unsafe_paths_and_non_regular_files(self):
        with self.assertRaisesRegex(ValueError, "non-temporary"):
            probe.prepare(self.parent)
        with self.assertRaisesRegex(ValueError, "invalid probe ID"):
            probe._prepare_at(self.fd, self.parent, "../elsewhere")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            probe._check_at(self.fd, self.parent, self.id, "none")
        self.file.symlink_to("elsewhere")
        with self.assertRaises(OSError):
            probe._check_at(self.fd, self.parent, self.id, "0" * 64)
        self.file.unlink()
        os.mkfifo(self.file)
        with self.assertRaisesRegex(ValueError, "not a regular file"):
            probe._check_at(self.fd, self.parent, self.id, "0" * 64)
