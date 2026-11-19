import unittest
from empirical.sipp_mobility.ingest import normalize, integer, FIELDS


def row(m=1, **kw):
    r=dict(SSUID='00000000000001',PNUM='101',SPANEL='2023',SWAVE='1',MONTHCODE=str(m),
           ERESIDENCEID='100001',ARESIDENCEID='1',TMOVER='' if m == 1 else '1',
           AMOVER='0' if m == 1 else '7',RIN_UNIV='1',THHLDSTATUS='2',TEHC_ST='01',TAGE_EHC='18')
    return r | kw


class IngestTests(unittest.TestCase):
    def test_raw_blanks_flags_and_return(self):
        rows=[row(m, ERESIDENCEID='100002' if m == 6 else '100001',
                  TMOVER='2' if m in (6,7) else '' if m==1 else '1') for m in range(1,13)]
        out=normalize(rows)
        self.assertEqual(out['diagnostic']['totals']['complete_endpoint_return_people'],1)
        self.assertEqual(out['raw_codes']['AMOVER'],{'0':1,'7':11})
        self.assertEqual(out['diagnostic']['totals']['flagged_move_months'],2)
        self.assertEqual(out,normalize(iter(reversed(rows))))

    def test_niu_zero_never_nonmove(self):
        for value in ('', '.', '.N', 'N', '0'):
            out=normalize([row(), row(2,TMOVER=value)])
            self.assertEqual(out['diagnostic']['totals']['flag_observed_months'],0)
        out=normalize([row(),row(2,ARESIDENCEID='0',AMOVER='0',TMOVER='2')])
        self.assertEqual(out['diagnostic']['totals']['residence_comparable_transitions'],0)
        self.assertEqual(out['diagnostic']['totals']['flagged_move_months'],0)

    def test_domestic_frame_and_baseline(self):
        out=normalize([row(),row(2,TEHC_ST='61'),row(3,TMOVER='2'),row(4,RIN_UNIV='2')])
        self.assertEqual(out['suppression']['outside_observation_universe_rows'],2)
        self.assertEqual(out['suppression']['flag_without_domestic_previous_month'],1)
        self.assertEqual(out['diagnostic']['totals']['flagged_move_months'],0)
        for kw,reason in [({'RIN_UNIV':'2'},'january_not_in_frame'),({'TEHC_ST':'61'},'january_not_domestic'),
                          ({'TAGE_EHC':''},'january_age_missing'),({'TAGE_EHC':'17'},'january_under18')]:
            self.assertEqual(normalize([row(**kw)])['excluded_people'],{reason:1})
        self.assertEqual(normalize([row(2)])['excluded_people'],{'no_january':1})

    def test_retained_aggregate_accounting(self):
        import json
        from pathlib import Path
        r=json.loads((Path(__file__).resolve().parents[2]/'validation/sipp_wave1/report.json').read_text())['result']
        d=r['diagnostic']; t=d['totals']
        self.assertEqual(r['selected_wave1_people'], d['baseline_adults']+sum(r['excluded_people'].values()))
        self.assertEqual(t['observed_person_months']+t['missing_person_months'],12*d['baseline_adults'])
        for num,den,share in [('repeat_residence_change_people','complete_residence_histories','repeat_residence_share_complete'),
                              ('repeat_flagged_people','complete_flag_histories','repeat_flag_share_complete')]:
            f=d[share]
            self.assertEqual(t[num]*f['denominator'],t[den]*f['numerator'])
        self.assertFalse(r['weighted'])
        self.assertIsNone(r['confidence_intervals'])

    def test_guard_schema_keys_duplicates(self):
        with self.assertRaises(ValueError):normalize([row(),row()])
        with self.assertRaises(ValueError):normalize([row(SPANEL='2022')])
        with self.assertRaises(ValueError):normalize([row(TMOVER='8')])
        with self.assertRaises(ValueError):normalize([row(SSUID='1')])
        with self.assertRaises(ValueError):normalize([{k:v for k,v in row().items() if k!='AMOVER'}])
        for v in ('-1','1.0','nan','٠١'):
            with self.assertRaises(ValueError): integer(v,range(8),'test')
        self.assertEqual(normalize([row(SWAVE='2')])['selected_wave1_rows'],0)


if __name__=='__main__': unittest.main()
