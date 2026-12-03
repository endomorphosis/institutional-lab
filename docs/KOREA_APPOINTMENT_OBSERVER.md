# South Korea: a finding, an appointment, and taking office

A governance model should not treat a recognized duty or favorable ruling as an executed action. This benchmark uses one documented South Korean Constitutional Court appointment and the related acting-office transition. Its purpose is to check how events are classified and dated, not to fit a distribution of institutional response times.

| Korea local date | Observed event | What is not implied |
|---|---|---|
| December 26, 2024 | The National Assembly elected three Constitutional Court candidates, including Ma Eun-hyuk, and notified the relevant authorities. | Election is not presidential appointment. |
| December 27, 2024 | The Assembly passed the impeachment motion against Prime Minister Han Duck-soo, then exercising presidential powers. His duties were suspended and Finance Minister Choi Sang-mok became acting president. | Temporary suspension is not final removal. |
| January 1, 2025 | The other two appointments were effective as stated in the court record; Ma was not appointed. | The same date is not assigned to Ma. |
| February 27, 2025 | The court unanimously found that the omission infringed the Assembly's court-composition authority. | The court did not declare Ma seated or itself grant the requested immediate appointment. |
| March 24, 2025 | The court rejected Han's impeachment and he returned as acting president. | He did not thereby become the elected president or appoint Ma on that date. |
| April 8, 2025 | Acting President Han reported that he had appointed Ma. | Han's statement separately nominated two other candidates; nomination is not the same act. |
| April 9, 2025 | The court chronicle records Ma taking office. | The chronicle does not establish the hour or the legal effective date of the appointment instrument. |

The first four entries draw on the [court's Korean press summary of 2025Hun-Ra1](https://www.ccourt.go.kr/site/kor/ex/bbs/View.do?bcIdx=3001261&cbIdx=1195). The court dismissed as inadmissible the request to declare officeholder status or order immediate appointment. This did not negate the duty to act in line with the omission finding under Constitutional Court Act §66(2). The operative disposition was unanimous; three justices separately reasoned that the Assembly's February 14 ratification cured the omitted plenary authorization. The [government statement and dated release](https://www.opm.go.kr/opm/news/press-release.do?article.offset=1110&articleLimit=10&articleNo=158794&mode=view) corroborate the April 8 appointment report, and the [court's historical archive](https://ccourt.go.kr/site/history/02/10201000000002020101203.jsp) records the April 9 taking-office milestone. For the other two appointees the court also lists January 2 as taking office, distinct from their stated January 1 effective appointment.

## Calendar and threshold checks

From the finding to the appointment report is **40 calendar days**, and to taking office is **41**. The March 24 return falls inside the first interval, splitting it into **25 + 15**. From Assembly election the respective intervals are 103 and 104 days. These are date differences, not business-day counts, estimates of personal responsibility, or a legal deadline. A matched calendar comparison is not a causal design. The simple as-of observer reads only dated milestones by the requested calendar cutoff; it is not a legal determination of office status or information available in real time.

The [court summary of Han's impeachment, 2024Hun-Na9](https://www.ccourt.go.kr/site/kor/ex/bbs/View.do?bcIdx=4253139&cbIdx=1106), records **192 yes votes out of 192 cast**. With the 300-member reference denominator, 192 clears the ordinary majority of 151 by 41; it falls eight short of the presidential two-thirds threshold of 200. The court applied the ordinary rule to Han as prime minister even while he was acting president. The 200-vote comparison reflects the separate inadmissibility reasoning, not the operative rule for Han. The court's disposition was five votes to reject removal on the merits, one to remove, and two for inadmissibility. A sufficient Assembly tally did not imply final removal. The later appointer was a different person from the respondent in the February omission case, even though both exercised acting presidential functions.

## Formal, model, and evidence boundaries

[Lean](../lean/AppointmentObservation.lean) verifies that ordered as-of milestones distinguish finding, appointment and entry; that an intermediate date partitions an elapsed interval; and that the majority and two-thirds formulas satisfy their stated integer inequalities. The proof does not verify the source transcription, calendar law, actual exercise of state power, or a legal conclusion. Python computes the milestones and totals from pinned-source annotations. It does not simulate a new world or alter existing parameters.

This is one primary-source historical observation alongside one linked procedure, not a representative sample or empirical regime ranking. It separates formal finding and remedy from the actors and dates of execution and office entry. It does not identify the effect of the ruling, the handoff, the additional seat, or rules about removal on other outcomes.

## Reproduce

The report lists source download URLs, byte lengths, and SHA-256 digests. The dated listing for the government statement is cited separately, not byte pinned. Source verification is optional and compares exact bytes, not the interpretation of the Korean text. From the repository root:

```sh
python3 -m institutional_lab.korea_appointment_observer --verify-source-dir /path/to/sources \
  | diff -u validation/korea_appointment_observer/report.json -
python3 -m institutional_lab.korea_appointment_observer --as-of 2025-02-27
python3 -m unittest discover -s tests -p test_korea_appointment_observer.py -v
```
