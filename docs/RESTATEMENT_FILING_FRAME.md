# From an EDGAR filing frame to a recovery cohort

The [recovery-disclosure pilot](RESTATEMENT_RECOVERY.md) tests how to code
already identified cases. This separate pass tests **where the denominator
would come from**. Before screening outcomes, it fixed the first full
February 2026 workweek (February 2–6) and the exact SEC form **10-K/A**.
Both the SEC EDGAR [master index](https://www.sec.gov/Archives/edgar/daily-index/2026/QTR1/master.20260202.idx)
and independently parsed [form index](https://www.sec.gov/Archives/edgar/daily-index/2026/QTR1/form.20260202.idx)
return the same five accessions, with daily counts 2, 0, 2, 0 and 1.
These are separate layouts of the same feed, not independent data
providers. The unit is a filing, not a restatement, review or person.
EDGAR filing date determines membership, not the acceptance timestamp:
CONX was accepted January 30 but filed February 2.

| Form 10-K/A | Amendment purpose stated by issuer | Rendered recovery-analysis box |
| --- | --- | --- |
| [CONX](https://www.sec.gov/Archives/edgar/data/1823000/000110465926008770/tm263717d1_10ka.htm) | Add two exhibits | Unchecked |
| [Graphene & Solar Technologies](https://www.sec.gov/Archives/edgar/data/1497649/000190359626000024/gstx_10k.htm) | Add certifications | Not shown |
| [AMD](https://www.sec.gov/Archives/edgar/data/2488/000000248826000021/amd-20251227.htm) | Correct transposed operating metrics in MD&A | Unchecked |
| [Lesaka](https://www.sec.gov/Archives/edgar/data/1041514/000156276226000013/form10ka.htm) | Supply Part III originally designated for proxy incorporation | Unchecked |
| [Southwest](https://www.sec.gov/Archives/edgar/data/92380/000009238026000006/luv-20251231.htm) | Fix an exhibit hyperlink | Unchecked |

All five extracted XBRL instances report a false **financial-statement
error correction** flag, including Graphene & Solar, whose visible cover
does not show the question. None of the five contains a machine-readable
**recovery-analysis** flag. The distinct recovery-analysis question is
visibly unchecked on four covers. With cover review, the screen is
therefore four unchecked and one unknown, rather than five unknown in the
recovery tag alone. This is consistent with the SEC's
[conditional DEI validation](https://www.sec.gov/data-research/xbrl-validation-rendering/edgar-xbrl-validation-warnings):
the second tag is expected if the first flag is true. Absence is not an
explicit negative. Neither an unchecked box nor a corrected number in
MD&A is a zero-dollar compensation determination.

Lean checks that no evidence or conflicting evidence cannot establish a
negative or affirmative checkbox, and that a positive result must have
support from a source. It does not verify the source documents. The
offline report replays the pinned transcription. An optional raw replay
checks SHA-256 and exact accession membership in both layouts and
re-extracts DEI facts. Visible markings and amendment reasons were
reviewed separately in the filings; these are manual fields.

This frame is complete **only for the specified form and dates**, not
for qualifying restatements or recovery analyses. No filing in it
advertises a recovery review, and the outcome denominator is left null.
Do not extrapolate 0/5 to an executive-compensation loss or collection
rate. Original reports, interim-only corrections, other forms and
incorporated or later proxy disclosures are outside this screen. The
[SEC staff's Q104.21–104.25](https://www.sec.gov/rules-regulations/staff-guidance/corporation-finance-interpretations/exchange-act-forms)
explains why a cover-only screen cannot find all reviews. A next stage
should fix an issuer/time window, add original reports and proxy routes,
and deduplicate by issuer and restatement determination before looking at
recovery outcomes. No simulation values change.
The [paired filing-lineage audit](RESTATEMENT_FILING_LINEAGE.md)
traces originals and proxies for these same five amendments.

```sh
python -m empirical.restatement_filing_frame.assay
python -m unittest discover -s empirical/tests -p test_restatement_filing_frame.py -v
```

For raw verification, save each listed date's master and form index as
`{kind}.{YYYYMMDD}.idx` from the QTR1 directory, each complete EDGAR
submission as `{accession}.txt` from its index path, and each SEC
extracted instance (listed on its filing-detail page) as
`{accession}.xml` in one directory. Pass that directory to the assay.
Digests pin the index bytes, primary-document payload inside the
submission, and extracted instance bytes.
