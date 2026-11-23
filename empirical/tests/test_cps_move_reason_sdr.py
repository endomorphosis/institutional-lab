import json
from pathlib import Path
import unittest

from empirical.cps_move_reason_sdr import assay as a


def fake_row(h,p,point,reps=None):
    reps = [point]*160 if reps is None else reps
    return (''.join(f'{n:09d}' for n in [point,*reps])+f'{h:05d}{p:02d}').encode()+b'\n'


class CPSSurveyReplicationTests(unittest.TestCase):
    def test_paired_replication_preserves_covariance(self):
        groups = {}
        for name, offset in zip(a.GROUPS,(0,20),strict=True):
            for s in a.SELECTIONS:
                groups[name,s,'total'] = [100]*161
                groups[name,s,'employment'] = [25+offset]+[24+offset,26+offset]*80
                groups[name,s,'housing'] = [75-offset]+[76-offset,74-offset]*80
        out = a.estimates(groups)['all']['employment']
        self.assertAlmostEqual(out['local']['se'],.02)
        self.assertAlmostEqual(out['cross']['se'],.02)
        self.assertLess(out['cross_minus_local']['se'],1e-15)
        self.assertAlmostEqual(out['cross_minus_local']['point'],.20)

    def test_same_full_weight_precision_and_key_match(self):
        persons = {(1,41):(2,5,0,100),(3,42):(4,11,1,80)}
        reps = [10049,-30]+[12000]*158
        local = fake_row(1,41,10049,reps)
        cross = fake_row(3,42,8050)
        g,t,audit = a.sums(persons,[cross,local])
        self.assertEqual(t[0],18099)
        self.assertEqual(g['intracounty','all','employment'][:3],[10000,10049,-30])
        self.assertEqual(audit['max_abs_full_weight_delta_1e4'],50)
        self.assertEqual(audit['any_negative_replicate_weight'],1)
        self.assertNotIn(('domestic_intercounty','known_unflagged','housing'),g)
        for invalid in ([cross], [local,local], [local,fake_row(3,42,8051)], [local,cross[:-8]]):
            with self.assertRaises(ValueError):
                a.sums(persons,invalid)

    def test_official_checksums_and_pinned_sampling_distinction(self):
        t=a.load_totals()
        self.assertEqual((len(t),t[0],t[-1]),(161,3385548891971,3386003659525))
        r=json.loads(Path(a.HERE/'report.json').read_text())
        self.assertEqual(r['audit']['matched'],134729)
        self.assertEqual(r['official_weight_totals_verified'],161)
        for s in a.SELECTIONS:
            row=r['results'][s]
            self.assertGreater(row['employment']['cross_minus_local']['normal95'][0],0)
            self.assertLess(row['housing']['cross_minus_local']['normal95'][1],0)
            for k in a.REASONS:
                z=row[k]
                self.assertAlmostEqual(z['local']['se']**2+z['cross']['se']**2-
                                       2*z['scope_covariance'],z['cross_minus_local']['se']**2)
