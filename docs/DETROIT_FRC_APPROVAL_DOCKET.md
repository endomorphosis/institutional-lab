# A listed contract is not a recorded approval

A fiscal reviewer can defer a contract even after it appears in an
approval package. Detroit's April 2018 municipal contract docket makes
that difference measurable while showing why an approval is still not
a disbursement.

## What the records show

[City Resolution 2018-9 and Exhibit A](https://www.michigan.gov/treasury/-/media/Project/Websites/treasury/FRC/City/2018/2018_Detroit_FRC_City_Resolution_20189.pdf?hash=071B25F7BDE6162F551C6676416032FB&rev=65053fe0443e4e64a81c73b5fb6a89cf)
list 12 requests and exclude anything the Financial Review Commission
(FRC) removed in its voting minutes. The
[April 16 approved minutes](https://www.michigan.gov/treasury/-/media/Project/Websites/treasury/FRC/City/2018/2018_41618_Detroit_FRC_City_Meeting_Minutes.pdf?hash=15914A325B20B8E67AEC5626900CF9FB&rev=3441329a1f724adc87230468594bc070)
explicitly exclude row one, the hydrant contract 6001392, pending City
Council review. The [April 20 approved minutes](https://www.michigan.gov/treasury/-/media/Project/Websites/treasury/FRC/City/2018/2018_42018_Detroit_FRC_City_Special_Meeting_Minutes.pdf?hash=93D50850DCCD5446F5DC437F4A693419&rev=eb1a23c39c50429fafab0ed04c487683)
record the procurement officer's account that Council approved it and
that the commission then approved the request under Resolution 2018-11.

| Effective vote date, reconstructed retrospectively | Approved in April 16 docket | Displayed amount of approved rows | Displayed amount not yet approved |
|---|---:|---:|---:|
| Apr 16 | 11 / 12 | $8,284,771.89 | $5,205,100.92 |
| Apr 20 | 12 / 12 | $13,489,872.81 | $0 |

The four-day interval between the meetings is not a payment-delay
estimate. The held row is 8.3% of docket rows and 38.6% of displayed
amount. The latter is the sum of exhibit entries. It includes a revenue
contract displayed at zero and is not a net fiscal amount, commitment
book, or sum of cash payments. The docket selects requests sent for
review; it is not a denominator for the city's procurement or approval
rate.

## Keep the clocks separate

[Resolution 2018-11](https://www.michigan.gov/treasury/-/media/Project/Websites/treasury/FRC/City/2018/2018_Detroit_FRC_City_Resolution_201811.pdf?hash=1F96B45EB372F4C0A7FA3D3C21D9BBDC&rev=c3cae607374e477e97f688305d7d38a3)
names April 20 in its operative record. Its exhibit instead has an
April 30 heading, identifies a Council date of April 17, and lists a
CFO date of April 30. The replay preserves the later exhibit dates
without overwriting the vote date or inferring when CFO signoff first
occurred. In particular, the FRC vote does not establish that every city
authorization was complete, a contract was executed, or money moved.
Both sets of minutes were approved June 25; the replay attributes the
votes to the meetings and does not claim what an observer knew then.

[Resolution 2018-13](https://www.michigan.gov/treasury/-/media/Project/Websites/treasury/FRC/City/2018/2018_Detroit_FRC_City_Resolution_201813.pdf?hash=390896EA361ED420A8373DD5E51E3C3F&rev=71870ae0588c4d56939317fbcf9380cf)
subsequently granted a waiver effective April 30 through June 30, 2019,
subject to conditions and continued monitoring. It is not part of the
approval numerator and not evidence that scrutiny ceased. No post-waiver
procurement outcomes are measured.

[Lean 4](../lean/ApprovalDocket.lean) proves the partition of the listed
amount into approved and other as of a vote cutoff for a fixed docket
with one recorded approval date per row. A future or missing vote is
not counted as approved, but the latter is not proof of a denial.
The proof is not an interpretation of the law or a certification of
the source extraction. This benchmark informs how to measure approval
layers, not a causal estimate of oversight, a claim of actual treasury
custody, or evidence of regime performance. No society worlds were run.

```sh
python3 -m empirical.detroit_frc_approval.replay
python3 -m empirical.detroit_frc_approval.replay --source-dir ../source
python3 -m unittest discover -s empirical/tests -p test_detroit_frc_approval.py -v
```

The second command verifies all five pinned PDFs and checks the
displayed contract rows plus key markers in the minutes and resolutions.
See the [source metadata](../empirical/detroit_frc_approval/source.json).
