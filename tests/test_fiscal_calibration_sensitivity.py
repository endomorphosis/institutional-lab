from fractions import Fraction as F
from pathlib import Path
import csv,hashlib,json,subprocess,sys,tempfile,unittest
from empirical.v24.fiscal_calibration_sensitivity import assessment,_extrema
from empirical.v24.calibration_sensitivity import fit_window
from institutional_lab.empirical_exit_game import _hash
from institutional_lab.empirical_labor_exit_bridge import labor_owner_values
from empirical.v22.evaluate import ROOT

class FiscalSensitivityTests(unittest.TestCase):
    def test_baseline_parity_identity_and_exact_extrema(self):
        report=assessment(ROOT/'sources/monthly.csv');old=json.loads(Path('validation/labor_exit_fiscal_moments/stress_assessment.json').read_text())
        for cap,case in report['fits']['pooled_24']['cases'].items():
            prior=old['cases']['rolling'][cap]
            self.assertEqual(case['full_assay_sha256'],_hash(prior));self.assertEqual(case['expected_discounted_total'],prior['fiscal_ledger']['expected_discounted_total'])
        for window in (12,18,24):
            fit=report['fits'][f'pooled_{window}'];matrix,provenance=fit_window(ROOT/'sources/monthly.csv',window)
            self.assertEqual(fit['fit'],provenance)
            values=labor_owner_values(matrix,(6,1,2),F(19,20),12)['state_owner_pv']
            self.assertEqual(list(map(F,fit['state_owner_values'])),list(values))
        identity=report['fits']['identity_benchmark'];factor=sum(F(19,20)**k for k in range(1,13))
        self.assertEqual(list(map(F,identity['state_owner_values'])),[6*factor,factor,2*factor])
        for cap,section in report['pooled_window_extrema'].items():
            for owner,extrema in enumerate(section['expected_discounted_total']):
                values={k:F(report['fits'][k]['cases'][cap]['expected_discounted_total'][owner]) for k in ('pooled_12','pooled_18','pooled_24')}
                self.assertEqual(F(extrema['minimum']),min(values.values()));self.assertEqual(F(extrema['maximum']),max(values.values()))
                self.assertEqual(extrema['minimizing_fit_ids'],[k for k,v in values.items() if v==min(values.values())])
                self.assertEqual(extrema['maximizing_fit_ids'],[k for k,v in values.items() if v==max(values.values())])
                self.assertNotIn('identity_benchmark',extrema['minimizing_fit_ids']+extrema['maximizing_fit_ids'])
            def check(extrema,extract):
                vals={k:extract(report['fits'][k]['cases'][cap]) for k in ('pooled_12','pooled_18','pooled_24')}
                self.assertEqual(extrema,_extrema(vals))
            for key in ('expected_discounted_extraction_gain','expected_discounted_net_receipts'):
                for i,extrema in enumerate(section[key]):check(extrema,lambda c,key=key,i=i:c[key][i])
            for i in (0,1):
                for j in (0,1):check(section['covariance_matrix'][i][j],lambda c,i=i,j=j:c['covariance_matrix'][i][j])
            check(section['aggregate_total_variance'],lambda c:c['aggregate_total_variance'])
            for rid,extrema in section['per_resident_moved_probability'].items():check(extrema,lambda c,rid=rid:c['per_resident_moved_probability'][rid])
            for extrema in section['per_resident_moved_probability'].values():
                if cap=='0':self.assertEqual(len(extrema['minimizing_fit_ids']),3)
        self.assertEqual(_extrema({'a':'1/3','b':'2/6','c':'1/2'})['minimizing_fit_ids'],['a','b'])
        evidence=report['prior_forecast_evidence'];self.assertEqual(evidence['sha256'],hashlib.sha256(Path(evidence['path']).read_bytes()).hexdigest())

    def test_future_invariance_reproduction_and_cli(self):
        path=ROOT/'sources/monthly.csv';report=assessment(path);retained=json.loads(Path('validation/fiscal_calibration_sensitivity/stress_assessment.json').read_text())
        for k,v in report.items():self.assertEqual(retained[k],v)
        prior=Path('validation/labor_exit_fiscal_moments/stress_assessment.json');before=prior.read_bytes()
        with tempfile.TemporaryDirectory() as directory:
            with path.open() as stream:reader=csv.DictReader(stream);fields=reader.fieldnames;rows=list(reader)
            for row in rows:
                if row['month'].startswith('2024'):
                    for key in fields[1:]:row[key]=str(float(row[key])*1.01)
            changed=Path(directory)/'changed.csv'
            with changed.open('w') as stream:writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            self.assertEqual(report,assessment(changed))
            # Training malformed tiny exponent is rejected by bounded exact parser.
            rows[1]['EE']='1e-1000000000'
            with changed.open('w') as stream:writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader();writer.writerows(rows)
            with self.assertRaises(ValueError):assessment(changed)
            output=Path(directory)/'report.json';cmd=[sys.executable,'-m','empirical.v24.fiscal_calibration_sensitivity','--output',str(output)]
            run=subprocess.run(cmd,capture_output=True,text=True);self.assertEqual(run.returncode,0,run.stderr)
            self.assertEqual(json.loads(output.read_text()),retained);self.assertNotEqual(subprocess.run(cmd,capture_output=True).returncode,0)
            forbidden=ROOT/'forbidden-fiscal-sensitivity.json';self.assertNotEqual(subprocess.run(cmd[:-1]+[str(forbidden)],capture_output=True).returncode,0);self.assertFalse(forbidden.exists())
        self.assertEqual(prior.read_bytes(),before)

if __name__=='__main__':unittest.main()
