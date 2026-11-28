# A filing amendment is not a replacement for every observation

The [fixed five-amendment screen](RESTATEMENT_FILING_FRAME.md) found no
checked financial-statement error-correction cover boxes. Pairing all five
amendments with their original annual reports changes the observation:
**one original cover was checked**. A database that kept only the most
recent annual filing by issuer and fiscal period would miss that signal.
It could also confuse an administrative amendment with a later change to
the original facts.

| Issuer and fiscal year end | Original EDGAR filing day | Amendment filed | Error-correction cover: original / amendment | Traced proxy filed |
| --- | --- | --- | --- | --- |
| [AMD](https://www.sec.gov/Archives/edgar/data/2488/000000248826000018/amd-20251227.htm), 2025-12-27 | 2026-02-04 | 2026-02-04 | Unchecked / unchecked | [2026-03-27](https://www.sec.gov/Archives/edgar/data/2488/000119312526129057/d85856ddef14a.htm) |
| [Southwest](https://www.sec.gov/Archives/edgar/data/92380/000009238026000004/luv-20251231.htm), 2025-12-31 | 2026-02-05 | 2026-02-06 | No / no | [2026-03-27](https://www.sec.gov/Archives/edgar/data/92380/000119312526127237/d121727ddef14a.htm) |
| [Lesaka](https://www.sec.gov/Archives/edgar/data/1041514/000156276225000245/form10k.htm), 2025-06-30 | 2025-09-29 | 2026-02-04 | Checked / unchecked | [2025-10-29](https://www.sec.gov/Archives/edgar/data/1041514/000106299325016371/formdef14a.htm) |
| [Graphene & Solar](https://www.sec.gov/Archives/edgar/data/1497649/000190359625000341/gstx_10k.htm), 2024-09-30 | 2025-07-15 | 2026-02-02 | Not shown / not shown | Not traced |
| [CONX](https://www.sec.gov/Archives/edgar/data/1823000/000110465925116870/conxu-20241231x10k.htm), 2024-12-31 | 2025-11-28 | 2026-02-02 | Unchecked / unchecked | Not traced |

This table compares visible cover answers; Graphene & Solar's amendment
has a separate false machine tag, as recorded in the filing-frame pilot.
Its original and amendment both have a September 30 fiscal period. The
two questions are distinct: Lesaka's separate recovery-analysis box was
unchecked in both annual filings. Its original pointed to a future proxy
for Part III. The proxy was filed 121 calendar days after fiscal year end
and discusses the clawback policy. The later
[Part III amendment](https://www.sec.gov/Archives/edgar/data/1041514/000156276226000013/form10ka.htm)
explains that the proxy did not meet the intended 120-day incorporation
window. The amendment does not include financial statements. This is
not a change of recovery status or proof of either recovery or zero
recovery. The proxies here are traced disclosure routes; a general
clawback policy is not a case determination.

**Replay.** Issuer CIK and fiscal period link documents; accession and
filing date retain each observation. An inclusive filing-date cutoff
changes visibility, not the fixed sample. The same-day AMD comparison
uses original/amendment lineage as an ordering convention; both are
visible on that day, and the assay does not reconstruct intraday order.
An early cutoff is retrospective within a sample selected by later
amendments; it is not a contemporaneously selected universe of issuers.
Untraced proxies are unknown, not absent.

**Verification and limits.** Lean proves that a later unchecked cover
cannot erase an earlier observed positive in append-only history, and
that a future filing cannot change the as-known positive indication. SQL
independently checks cutoff behavior and the two annual summaries.
Nothing in Lean establishes source facts or the accuracy of reporting.
These five lineages are selected by the earlier amendment frame, not a
census of original 10-Ks. Ever observing a checked error-correction box
is not the same as finding a qualifying review, seeing a financial loss,
or showing anything about sovereign governance. The recovery denominator
remains unset and no simulation values change.

```sh
python -m empirical.restatement_filing_lineage.assay
python -m empirical.restatement_filing_lineage.assay 2025-10-28
python -m unittest discover -s empirical/tests -p test_restatement_filing_lineage.py -v
```
