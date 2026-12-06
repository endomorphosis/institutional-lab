"""Case-linked custody reconciliation, not a population payout estimator."""
import argparse
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import subprocess

HERE = Path(__file__).resolve().parent
CASE = '3-15429'
ARCHIVE = ('https://www.sec.gov/enforcement-litigation/distributions-harmed-investors/'
           'distributions-commission-administrative-proceedings-notices-orders-pertaining-'
           'disgorgement-fair/archive-terminated-fair-funds-disgorgement-plans')
SOURCES = {
    'order': ('2013/33-9442.pdf', 'cfcf0cb7afa5bfb23e9955a3c5280b4962b9adfb593f12855edfbcb22510ced9'),
    'plan': ('2016/34-78100-amended-plan.pdf', 'fc2c0d6ce4fcc39940d5efd0b8a7ee1bb5e69696b6b5fdec3f5fd62287599014'),
    'authorization': ('2016/34-78173.pdf', 'c6b0a42081029438f4d06731b3b86c9c1acddb1b97a8a6a68a87f8b252ee7c0e'),
    'closure': ('2026/34-106869.pdf', '23e336461bde1da09429db96acb855e3801ed1190ab8f93721fa81e02f3f57b0'),
}
AMT = r'\$([0-9,]+(?:\.[0-9]{2})?)\b'


def capture(text, pattern):
    hits = re.findall(pattern, text)
    if len(hits) != 1:
        raise ValueError(f'Expected unique source clause: {pattern!r}')
    return hits[0]


def cents(text):
    return int(100 * Decimal(text.replace(',', '')))


def extract(texts):
    if set(texts) != set(SOURCES):
        raise ValueError('Missing or extra case source')
    o,p,a,c = (' '.join(texts[k].split()) for k in SOURCES)
    if any(f'File No. {CASE}' not in t or 'North East Capital' not in t
           or 'Vicidomine' not in t for t in (o,p,a,c)):
        raise ValueError('Case identity mismatch')
    capture(o,r'Release No\. 70223 / August 16, 2013')
    capture(a,r'Release No\. 78173 / June 28, 2016')
    capture(c,r'Release No\. 106869 / November 10, 2026')
    capture(a,r'On June 17, 2016, the Commission issued an Order Approving Amended Plan')
    fields = {
        'disgorgement': (o, rf'disgorgement of {AMT}, prejudgment interest'),
        'prejudgment_interest': (o, rf'prejudgment interest of {AMT}, and a civil money penalty'),
        'civil_penalty': (o, rf'civil money penalty of {AMT}, for which'),
        'plan_paid_to_commission': (p, rf'Respondents ultimately paid a total of {AMT} in disgorgement'),
        'plan_additional_prejudgment_interest': (p, rf'additional prejudgment interest \({AMT}\)'),
        'plan_postjudgment_excluded': (p, rf'Respondents paid post judgment interest of {AMT} to the Commission\. The post judgment interest is not part of the Fair Fund'),
        'plan_fund_basis': (p, rf'calculated as follows: {AMT} in disgorgement'),
        'plan_reserve': (p, rf'less a reserve of {AMT} for taxes'),
        'plan_available': (p, rf'{AMT} is available for distribution'),
        'authorized': (a, rf'it is ORDERED that the Commission staff direct the payment of {AMT} from the Fair Fund'),
        'authorization_fund_basis': (a, rf'The Fair Fund is comprised of {AMT} with the Net Fair Fund'),
        'closing_received': (c, rf'The Respondents paid {AMT} into the Fair Fund and it earned'),
        'closing_earnings': (c, rf'it earned {AMT} in investment/interest income'),
        'closing_resources': (c, rf'in investment/interest income, for a total of {AMT}\.'),
        'closing_distributed': (c, rf'A total of {AMT} was successfully distributed'),
        'closing_expenses': (c, rf'An additional {AMT} was paid out of the Fair Fund'),
        'closing_dc_taxes': (c, rf'District of Columbia taxes of {AMT},'),
        'closing_bank_fees': (c, rf'investment bank fees of {AMT},'),
        'closing_tax_admin': (c, rf'tax administration fees and expenses of {AMT}\.'),
        'closing_residual': (c, rf'the remaining funds in the amount of {AMT} and any funds returned'),
    }
    return {key:cents(capture(text,pattern)) for key,(text,pattern) in fields.items()}


def load_pdfs(source_dir):
    texts = {}
    for key,(path,sha) in SOURCES.items():
        raw = (source_dir / Path(path).name).read_bytes()
        if hashlib.sha256(raw).hexdigest() != sha:
            raise ValueError(f'{key}: PDF digest mismatch')
        texts[key] = subprocess.run(['pdftotext','-layout','-','-'], input=raw,
                                    check=True,capture_output=True).stdout.decode()
    return extract(texts)


def reconcile(s):
    ordered = s['disgorgement']+s['prejudgment_interest']+s['civil_penalty']
    p = s['plan_fund_basis']
    received,earn,res = (s['closing_'+k] for k in ('received','earnings','resources'))
    authorized,cash,reserve,exp,tail = (s[k] for k in (
        'authorized','closing_distributed','plan_reserve','closing_expenses','closing_residual'))
    if (any(type(x) is not int or x < 0 for x in s.values())
            or ordered+s['plan_additional_prejudgment_interest'] != p
            or p+s['plan_postjudgment_excluded'] != s['plan_paid_to_commission']
            or p != s['authorization_fund_basis']
            or p != authorized+reserve or authorized != s['plan_available']
            or received+earn != res or cash+exp+tail != res
            or s['closing_dc_taxes']+s['closing_bank_fees']+s['closing_tax_admin'] != exp):
        raise ValueError('Source ledgers do not balance')
    timing = dict(order_release='2013-08-16', amended_plan_approval='2016-06-17',
                  authorization_release='2016-06-28', closure_release='2026-11-10',
                  closure_archive_listing='2026-11-11', individual_payout_dates=None)
    timing['authorization_to_closure_days'] = (
        date.fromisoformat(timing['closure_release']) -
        date.fromisoformat(timing['authorization_release'])).days
    return dict(case=CASE, units='integer USD cents', observed=s, timing=timing,
                bridge=dict(original_ordered=ordered,
                            closing_receipt_minus_plan_basis_unallocated=received-p,
                            resources_above_plan_basis=res-p,
                            expenses_above_reserve=exp-reserve,
                            authorized_minus_successfully_distributed=authorized-cash,
                            signed_successful_minus_authorization=(res-p)-(exp-reserve)-tail),
                scope='One closed case; no individual payout timing, cohort recovery rate, or causal estimate.')


def encode(x):
    return json.dumps(x,indent=2,sort_keys=True)+'\n'


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir',type=Path)
    args = parser.parse_args()
    retained = json.loads((HERE/'source_rows.json').read_bytes())
    if args.source_dir is not None and load_pdfs(args.source_dir) != retained:
        raise ValueError('Raw PDF replay differs from retained input')
    print(encode(reconcile(retained)),end='')
