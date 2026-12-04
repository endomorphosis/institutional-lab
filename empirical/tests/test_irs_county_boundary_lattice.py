from copy import deepcopy
from itertools import combinations
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from empirical.irs_county_mobility import boundary_lattice as lattice

ROOT = Path(__file__).resolve().parents[2]
REPORT = lattice.SOURCE.with_name("boundary_lattice_report.json")


class IrsCountyBoundaryLatticeTest(unittest.TestCase):
    def test_every_directed_bridge_independently_from_donor(self):
        donor = json.loads(lattice.SOURCE.read_bytes())
        receipt = json.loads(REPORT.read_bytes())
        keys = sorted(donor["panel"])
        scopes = [ss for n in (1, 2, 3) for ss in combinations(keys, n)]
        for year, wave in donor["waves"].items():
            rows = receipt["waves"][year]["subsets"]
            self.assertEqual([tuple(row["members"]) for row in rows], scopes)
            for members, row in zip(scopes, rows, strict=True):
                for i, metric in enumerate(("n1", "agi_kusd")):
                    for direction, idx in (("incoming", 1), ("outgoing", 0)):
                        outside = sum(wave["counties"][a]["outside_panel_only"][direction][metric]
                                      for a in members)
                        cross = sum(cell[i + 2] for cell in wave["internal_cells"]
                                    if cell[idx] in members and cell[1 - idx] not in members)
                        internal = sum(cell[i + 2] for cell in wave["internal_cells"]
                                       if cell[0] in members and cell[1] in members)
                        domestic = sum(wave["counties"][a]["all_domestic_movers"][direction][metric]
                                       for a in members)
                        self.assertEqual(row["own_boundary"][direction][metric], outside + cross)
                        self.assertEqual(row["own_boundary"][direction][metric], domestic - internal)
                        self.assertEqual(row["fixed_exterior_only"][direction][metric], outside)
                        self.assertEqual(row["own_minus_fixed_bridge_via_excluded_panel_members"]
                                         [direction][metric], cross)
                        self.assertEqual(row["internal_total_removed_from_each_direction"][metric], internal)
                    self.assertEqual(row["own_boundary"]["net_incoming_minus_outgoing"][metric],
                                     sum(wave["counties"][a]["all_domestic_movers"]["net"][metric]
                                         for a in members))

    def test_strict_sign_landmarks_and_full_panel_parity(self):
        waves = json.loads(REPORT.read_bytes())["waves"]
        refs = {
            "2022-2023": ([["41051"], ["41067", "53011"]], [["41067", "53011"]], (1, 2), (-492, -757202)),
            "2023-2024": ([["41051"], ["41051", "41067"], ["41067", "53011"]], [], (3, 4), (405, -706915)),
        }
        for year, (n1, agi, (own, fixed), (n1_net, agi_net)) in refs.items():
            wave = waves[year]
            summary = wave["summary"]
            self.assertEqual(summary["strict_own_vs_fixed_sign_reversals"], {"n1": n1, "agi_kusd": agi})
            self.assertEqual({k: len(v) for k, v in summary["strictly_opposed_n1_agi_net_signs"].items()},
                             {"own_boundary": own, "fixed_exterior_only": fixed})
            last = wave["subsets"][-1]
            self.assertEqual(last["own_boundary"], last["fixed_exterior_only"])
            self.assertEqual(last["own_boundary"]["net_incoming_minus_outgoing"],
                             {"n1": n1_net, "agi_kusd": agi_net})

    def test_no_diagonal_zero_fill_or_partial_internal_support(self):
        raw = json.loads(lattice.SOURCE.read_bytes())
        wave = raw["waves"]["2022-2023"]
        for mutate in (
            lambda cells: cells.pop(),
            lambda cells: cells.append(list(cells[0])),
            lambda cells: cells.append(["41051", "41051", 20, 30]),
        ):
            changed = deepcopy(wave)
            mutate(changed["internal_cells"])
            with self.assertRaises(ValueError):
                lattice.build_wave(changed, raw["panel"])

    def test_inconsistent_internal_cell_with_unchanged_margins_rejected(self):
        raw = json.loads(lattice.SOURCE.read_bytes())
        wave = raw["waves"]["2022-2023"]
        wave["internal_cells"][0][3] += 1
        with self.assertRaisesRegex(ValueError, "bridge does not reconcile"):
            lattice.build_wave(wave, raw["panel"])

    def test_pinned_donor_drift_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            altered = Path(tmp) / "agi_balance.json"
            altered.write_bytes(lattice.SOURCE.read_bytes() + b" ")
            with self.assertRaisesRegex(ValueError, "SHA256 mismatch"):
                lattice.replay(altered)

    def test_cli_byte_replay_and_no_overwrite(self):
        cmd = [sys.executable, "-m", "empirical.irs_county_mobility.boundary_lattice"]
        replay = subprocess.run(cmd, cwd=ROOT, check=True, capture_output=True).stdout
        self.assertEqual(replay, REPORT.read_bytes())
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "report"
            subprocess.run(cmd + ["--output", str(output)], cwd=ROOT, check=True, capture_output=True)
            self.assertEqual(output.read_bytes(), REPORT.read_bytes())
            blocked = subprocess.run(cmd + ["--output", str(output)], cwd=ROOT, capture_output=True)
            self.assertNotEqual(blocked.returncode, 0)
            self.assertEqual(output.read_bytes(), REPORT.read_bytes())


if __name__ == "__main__":
    unittest.main()
