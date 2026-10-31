import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CliTests(unittest.TestCase):
    def test_society_json(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "run.json"
            subprocess.run([sys.executable, "-m", "institutional_lab.cli", "society",
                            "--horizon", "2", "--material-weight", "5", "--output", str(path)],
                           check=True, capture_output=True, timeout=30)
            result = json.loads(path.read_text())
            self.assertEqual(result["horizon"], 2)
            self.assertEqual(result["material_utility_weight"], 5)
            self.assertEqual(len(result["trace"]), 2)

    def test_paired_json(self):
        result = subprocess.run([sys.executable, "-m", "institutional_lab.cli", "paired",
                                 "--seeds", "1", "--horizon", "2", "--material-weight", "0"],
                                check=True, capture_output=True, text=True, timeout=30)
        runs = json.loads(result.stdout)["runs"]
        self.assertEqual(len(runs), 4)
        self.assertEqual(len({r["initial_physical_population_sha256"] for r in runs}), 1)

    def test_zero_seeds_rejected(self):
        result = subprocess.run([sys.executable, "-m", "institutional_lab.cli", "paired",
                                 "--seeds", "0"], capture_output=True, text=True, timeout=30)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--seeds must be positive", result.stderr)


if __name__ == "__main__":
    unittest.main()
