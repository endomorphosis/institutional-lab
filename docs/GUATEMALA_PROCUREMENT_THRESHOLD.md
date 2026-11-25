# Guatemala procurement: separate a legal threshold from favoritism

This benchmark replays the descriptive procurement patterns in Diego Romero's [*Bureaucratic Capacity and Political Favoritism in Public Procurement*](https://doi.org/10.1177/00104140241259448) (2025, online 2024) from the [public replication archive](https://doi.org/10.7910/DVN/LJLWKN). It uses the pinned bid-level Dataverse TAB export, file 10209638, and retains aggregates only. No outside code is executed and no firm or municipality identifiers are published.

The archive has 97,027 bid rows and 54,623 rows flagged as winning. Fig. 1's bid, award and sole-bidder panels use these row counts by year and connection proxy. To avoid overstating independent contract counts, we say *winning rows*: the archive contains 309 winning rows where the event reports multiple winners. Of 21,331 connected winning rows, 13,356 are sole-bidder wins (62.6%); the corresponding counts are 19,522 of 33,292 (58.6%) for other winning rows. These unadjusted rates condition on winning. The connection proxy is built from firms' earlier procurement with municipalities aligned with a mayor's political network, not a verified relationship or a mark of wrongdoing.

## Narrow windows around contract-value thresholds

Fig. 4 uses awarded rows between Q40,000 and Q140,000 and plots their prices. Rather than approximating the histogram's bin alignment, this replay counts symmetric Q2,000 windows and reports the exact center separately. Endpoints are included at the outside edges; at Q90,000 the lower side is [Q88,000, Q90,000), the center is exactly Q90,000, and the upper side is (Q90,000, Q92,000]. The [earlier procurement law](https://www.minfin.gob.gt/images/archivos/leyes/tesoreria/Decretos/DECRETO%20DEL%20CONGRESO%2057-92.pdf) and [the later consolidated text](https://www.rgae.gob.gt/wp-content/uploads/2024/07/Decreto-Numero-57-92-del-Congreso-de-la-Republica-Ley-de-Contrataciones-del-Estado-y-su-Reglamento.pdf) document the inclusive Q90,000 ceiling for ordinary direct purchasing. The detailed procedures changed during the sample period; the center counts should not be silently assigned to either strict side.

| Center and recorded procedure | Below | Exactly at center | Above |
| --- | ---: | ---: | ---: |
| Q80,000, direct | 506 | 104 | 495 |
| Q90,000, all | 5,520 | 283 | 16 |
| Q90,000, direct | 5,510 | 280 | 1 |
| Q90,000, cotización (competitive quote) | 10 | 3 | 15 |
| Q100,000, all | 76 | 8 | 33 |

The accumulation just below Q90,000 is present in all four connection-by-capacity groups. Using the authors' period-specific capacity split, high-capacity municipalities show 472 connected vs 2,255 other winning rows below the cutoff, compared with 3 vs 6 above. Low-capacity municipalities show 585 vs 2,208 below and 4 vs 3 above. The report also retains the Q5,000 and Q10,000 sensitivity windows, plus year-specific counts. Of the 5,520 rows immediately below Q90,000, 99.8% are direct purchases and 98.5% are from 2016–2019. Q80,000 shows exact-price heaping but relatively balanced strict sides for direct purchases. The comparison centers are descriptive checks, not estimates of the density that would prevail without the Q90,000 rule.

**Use in Institutional Lab.** A calibration that tags every near-ceiling purchase as a politically connected award would misread a pattern that occurs even among other firms and is strongly tied to the available procedure. Simulate an institutional ceiling and a separate favoritism mechanism; require the observation layer to retain the procedure, year, and exact-boundary mass. These data do not identify the shares of lawful cost minimization, contract splitting, or favoritism. Nor does conditioning on recorded procedure recover a causal effect, since the procedure itself changes at the limit. This exercise does not replicate the paper's regressions or its separate close-election design, and makes no claim about how constitutional regimes rank.

```sh
curl -fL https://dataverse.harvard.edu/api/access/datafile/10209638 -o gt-bid.tab
python -m empirical.guatemala_procurement_threshold.replay gt-bid.tab > /tmp/gt-threshold.json
diff -u empirical/guatemala_procurement_threshold/report.json /tmp/gt-threshold.json
python -m unittest empirical.tests.test_guatemala_procurement_threshold -v
```

The [project-link assay](PROCUREMENT_PROJECT_LINK.md) gives a formal example
of why the same eligible line amounts can represent either lawful projects
or fragmented awards, and tests the value of project-level evidence.
