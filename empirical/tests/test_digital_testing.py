import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile

from empirical.score_integrity import digital_testing as m


class DigitalTestingTests(unittest.TestCase):
    def test_absorption_and_cluster_se_against_explicit_design(self):
        import numpy as np
        import pandas as pd

        d = pd.DataFrame({
            m.MODE: [0, 1, 0, 0, 1, 0, 1, 1],
            m.STRATUM: ["a"] * 4 + ["b"] * 4,
            m.CLUSTER: [1, 2, 3, 4, 1, 2, 3, 4],
            "y": [20., 10., 30., 25., 50., 60., 70., 55.],
        })
        for adjusted in (False, True):
            p = d[m.MODE].eq(0).astype(float)
            extra = [d[m.STRATUM].eq("b").astype(float)] if adjusted else []
            x = np.column_stack([p, np.ones(len(d)), *extra])
            y = d.y.to_numpy()
            b = np.linalg.lstsq(x, y, rcond=None)[0]
            pinv = np.linalg.pinv(x)
            scores = [(pinv[0, j] @ (y - x @ b)[j])
                      for g in range(1, 5) if (j := d[m.CLUSTER].eq(g).to_numpy()).any()]
            var = (4 / 3) * (7 / (8 - x.shape[1])) * sum(s * s for s in scores)
            coef, se, n, g = m.fit(d, d.y, adjusted)
            self.assertAlmostEqual(coef, b[0], places=9)
            self.assertAlmostEqual(se, var**.5, places=9)
            self.assertEqual((n, g), (8, 4))

    def test_complete_cases_singletons_and_inclusive_threshold(self):
        import pandas as pd

        d = pd.DataFrame({
            m.MODE: [0, 1, 0, 1, 0, 1, 0],
            m.CLUSTER: [1, 2, 3, 4, 5, 6, None],
            m.STRATUM: ["a", "a", "a", "a", "b", "", "a"],
            "original": [75., 75., 74., 74., 80., 80., 80.],
            "retest": [75., 74., 75., 74., 80., 80., 80.],
        })
        self.assertEqual(len(m.sample(d, ("original", "retest"), False)), 5)
        keep = m.sample(d, ("original", "retest"), True)
        self.assertEqual(len(keep), 4)
        self.assertEqual(m.threshold_table(keep, "original", "retest", 75), [1, 1, 1, 1])

    def test_file_and_member_sizes_defended(self):
        with TemporaryDirectory() as tmp:
            p = Path(tmp) / "archive.zip"
            with ZipFile(p, "w") as archive:
                archive.writestr(m.ARCHIVE_MEMBER, "wrong")
            with self.assertRaisesRegex(ValueError, "member size"):
                m.read_source(p)
            p = Path(tmp) / "bad.dta"
            p.write_text("wrong")
            with self.assertRaisesRegex(ValueError, "file size"):
                m.read_source(p)

    def test_pinned_receipt_has_only_aggregate_results(self):
        p = Path(m.__file__).with_name("digital_testing_report.json")
        result = json.loads(p.read_text())
        self.assertEqual(result["source_sha256"], m.SOURCE_SHA)
        self.assertEqual(result["archive_sha256"], m.ARCHIVE_SHA)
        for panel, subjects in m.PUBLISHED.items():
            for subject, printed in subjects.items():
                self.assertEqual(tuple(tuple(v[:3]) for v in result["table2"][panel][subject]), printed)
        for subject in m.SUBJECTS:
            matched = result["paired"][subject]
            original, retest, gap = matched["matched_adjusted_paper_coefficients"]
            self.assertAlmostEqual(original - retest, gap, places=3)
            for arm in matched["arms"].values():
                self.assertTrue(all(sum(row) == arm["n"] for row in arm["counts"]))
        math = result["paired"]["math"]["arms"]
        self.assertEqual(math["paper"]["counts"][1], [225, 299, 41, 205])
        self.assertEqual(math["tablet"]["counts"][1], [57, 107, 124, 592])
