# One incumbent, two crowns, different records of removal

The [archived succession forecast](SUCCESSION_LABEL_TRANSPORT.md) changes
sign under two definitions of deposition in its 1600–1699 forward fold.
This selected case checks two distinct questions: what annual coding
compresses, and how much the result depends on two office spells held by
the same person.

## The named archive linkage

The [Dataverse source TSV](https://dataverse.harvard.edu/api/access/datafile/3876331)
identifies James II in both rows and records the same life years (1633–1701)
and reign years (1685–1689). The terminal English record is polity 8,
reign 281, ruler ID 249. The Scottish record is polity 25, reign 813, ruler
ID 744; the Scottish source styles him James VII. These are separate
office spells for the same person, not a duplicate archive key. Both
deposition flags are 1 for both rows. Neither flag is recoded in this audit.

| Documentary milestone | England | Scotland |
|---|---|---|
| Vacancy decision and legal description | 6 February 1689; abdication | 4 April 1689; forfeiture |
| Offer milestone | Formal offer, 13 February | Estates approve the offer declaration, 11 April |
| Acceptance | 13 February, recorded in The Gazette's chronology | Signed oath, 11 May |
| Later statute in this fixture | Bill of Rights assent, 16 December 1689 | Not encoded |

The English [Parliament chronology](https://www.parliament.uk/about/living-heritage/evolutionofparliament/parliamentaryauthority/revolution/overview/billofrights/)
and [enacted Bill of Rights](https://www.legislation.gov.uk/aep/WillandMarSess2/1/2/enacted?view=plain)
distinguish the February decision and offer from December assent.
[The Gazette's chronology](https://www.thegazette.co.uk/all-notices/content/104060)
dates the English acceptance and identifies the contemporary issue.
The Scottish [4 April vote](https://www.rps.ac.uk/search.php?action=fc&fn=william_and_mary_ms&google=&id=51458%3A&query=&type=ms&variants=),
[offer record](https://www.rps.ac.uk/search.php?action=print&filename=william_and_mary_trans&id=48734&type=trans)
with its [independent date corroboration in a later Scottish act](https://www.rps.ac.uk/search.php?action=print&filename=william_and_mary_ms&id=52657&type=ms),
and [11 May signed oath](https://www.rps.ac.uk/search.php?action=fc&fn=william_and_mary_trans&google=&id=49503%3A&query=lands&type=trans&variants=)
identify three different events; the April date is the estates' approval,
not delivery of the offer at Whitehall. The English statute's short-title
year **1688** does not change the dated February or December events.
Dates use source day/month and modern year numbering. The vacancy
declarations are 57 calendar days apart on that convention.

The [typed date fixture](../empirical/succession/james_lineage/evidence.json)
records whether a sourced milestone has happened **by** a cutoff, not whether
the office is still vacant or the archive was publicly accessible then.
Neither Kingdom's account establishes the date James lost effective
control, his consent, or the validity of either authority's reasons.
No Scottish assent record in this fixture means not encoded, not that no
Scottish act existed.

## Freeze the forecasts, omit both office spells

The originally fitted forecasts stay fixed (575 resolved training reigns).
Labels, the training risk set, smoothing, and cutoffs stay fixed. Omit only the two named
held-out scores and recompute each weighting from the remaining 70.
Positive figures mean the accession-label forecast has lower Brier loss.

| Held-out target | Authors' code: full → omit pair | Alternate code: full → omit pair |
|---|---:|---:|
| Reign weighted | +.001311 → **+.005623** | −.002516 → **−.000135** |
| Equal polity | +.003610 → **+.007965** | −.001546 → **+.000822** |

Thus the coding reversal remains when each reign gets the same weight,
but disappears when each polity gets the same weight. The alternate
reign-weighted result moves close to zero. This is post hoc case-deletion
sensitivity, not a new held-out sample, diagnosis of the cause of the
reversal, or a recommendation to discard the two rows.

[Lean 4](../lean/SuccessionJamesLineage.lean) checks a non-injective binary
coarsening, jurisdiction and date guards, and the cross-multiplied arithmetic
for the direction of a two-score deletion. It does not adjudicate legal
meaning, establish the historic facts, or verify a Python refinement.
No simulator default or regime comparison changes.

## Reproduce

```sh
python3 -m empirical.succession.james_lineage.audit
python3 -m empirical.succession.james_lineage.audit --raw-tsv /path/to/bloodisthicker_data.tab
python3 -m validation.succession_james_lineage.independent_review --raw-tsv /path/to/bloodisthicker_data.tab
python3 -m unittest empirical.tests.test_succession_james_lineage -v
```

[Exact result](../validation/succession_james_lineage/report.json).
[Omission protocol](../validation/succession_james_lineage/design.json) was
locked before calculation at 20:00:16 UTC on 6 December 2026. A later source
citation was strengthened without altering the stage dates or score protocol.
