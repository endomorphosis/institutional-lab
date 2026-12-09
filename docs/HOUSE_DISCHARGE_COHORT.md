# Closed House discharge cohort: an agenda right is not its execution

Runs 515 and 516 traced an alternate path and an exercised path,
respectively. This audit asks a different question: what denominator
is available if we include **all filed Rule XV petitions** in a closed
Congress, and what changes when the completion endpoint names the route?
It uses the 118th House, both sessions, without pooling it with the
already-selected 119th House examples.

## Observed records

The Clerk's [first](https://clerk.house.gov/DischargePetition/DischargePetitions?CongressNum=118)
and [second](https://clerk.house.gov/DischargePetition/DischargePetitions?CongressNum=118&Page=2)
listing pages, [final printed index](https://clerk.house.gov/reference-files/House-Calendar-118th-Congress.pdf#page=296)
(pp. 20–13 and 20–14), and final actions for [House resolutions](https://www.govinfo.gov/content/pkg/CCAL-118hcal-2025-01-03/html/CCAL-118hcal-2025-01-03-pt12.htm),
[House bills](https://www.govinfo.gov/content/pkg/CCAL-118hcal-2025-01-03/html/CCAL-118hcal-2025-01-03-pt9.htm)
and [House joint resolutions](https://www.govinfo.gov/content/pkg/CCAL-118hcal-2025-01-03/html/CCAL-118hcal-2025-01-03-pt10.htm)
agree on the subject and filing date for all **20** petition IDs.
The filed unit is a petition, not a unique underlying policy or bill.
Historical entry is read from the subject histories, not absence from
the final active calendar. The [CRS procedure account](https://www.congress.gov/crs-product/R45920)
independently describes the same two threshold-reaching petitions and
the alternate route for each.

| Petition and linked measures | 218 and calendar entry | House passage under suspension | Petition's special order tabled |
| --- | --- | --- | --- |
| [118-11](https://clerk.house.gov/DischargePetition/2024043011?CongressNum=118), H.Res. 961 / H.R. 5863 | May 15, 2024 | [May 21, roll 219](https://clerk.house.gov/Votes/2024219), **382–7**, as amended | May 21 |
| [118-16](https://clerk.house.gov/DischargePetition/2024091016?CongressNum=118), H.Res. 1410 / H.R. 82 | September 19, 2024 | [November 12, roll 456](https://clerk.house.gov/Votes/2024456), **327–75**, one Present | November 15 |

The two Clerk ledgers contain ordinals 1–218 with unique BioGuide IDs;
ordinal #218 in each ledger bears the date of calendar entry. That join
does not determine an order within a day. The elapsed time from entry
to passage was **6 and 54 civil days**, respectively. The May passage
and tabling dates tie; this ledger does not order them within that day
or supply the legislative-day maturity, notice or designation clock.
Both bills have the same number named by the corresponding petition.
H.R. 5863 passed **as amended**, so this is not a text-equivalence test.

The observed denominator ladder is **20 filed → 2 entered → 2 same-bill
House passages by the identified alternate route → 0 recorded direct
House passages through the petition's own special order**. The final
records document tabling of each special order, not its adoption.
They do not resolve whether a procedural attempt or notice occurred.
Do not classify downstream outcomes for the other 18 petitions from
non-entry alone. The result is a census of filings under one House,
not an estimated behavioral probability or a statement about enactment.

## Arithmetic and model boundary

Using BioGuide IDs, 202 and 200 petition signers voted Yea; 0 and 3
voted Nay. The rest were recorded Not Voting (16 and 15). All 218
were in each respective roll; a missing ID would be reported separately.
The rules-suspension vote requires two-thirds of counted Yeas plus
Nays; one Present on roll 456 is not in that denominator. At fixed
denominators the minimum is **260 of 389** and **268 of 402**. Even
218 hypothetical signer Yeas alone would be short **42 and 50**;
given the observed signer Yeas the gaps were **58 and 68**. This is
fixed-count arithmetic, not an abstention forecast, quorum replay,
or evidence that any particular nonsigner caused passage.

The [Python route model](../institutional_lab/house_discharge_cohort.py)
keeps the recorded direct gates and same-bill alternate passage as
separate flags. The [Lean proof](../lean/HouseDischargeCohort.lean)
shows that a direct-only and an alternate-only trace have the same
pooled outcome but different direct completion. It verifies the
two-thirds ceiling and the fixed-denominator shortfall, with a
smaller-denominator counterexample. These proofs do not check the
parser or establish historical facts.

A regime comparison that scores only “passed” cannot tell whether an
agenda right was exercised. A comparison that scores only “direct
passage” misses that these bills passed anyway. Preserve both fields
when testing a centralized route against a rules-based override.
These records do not identify whether the petitions induced alternate
scheduling, why either route was used, what would happen without it,
or which form of government performs better. No default society
parameters are changed.

## Reproduce

    python -m empirical.house_discharge_cohort.replay
    python -m empirical.house_discharge_cohort.replay --sources DIR
    HOUSE_DISCHARGE_COHORT_SOURCE_DIR=DIR python -m unittest empirical.tests.test_house_discharge_cohort -v
    make check

The [manifest](../empirical/house_discharge_cohort/sources.json)
pins ten official files. Their original bytes are not bundled. The
raw replay uses Poppler to extract the two printed index pages and
compares all derived bytes with the frozen observations and report.
