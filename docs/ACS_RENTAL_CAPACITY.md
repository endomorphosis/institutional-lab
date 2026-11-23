# A receiving market's vacant stock is not a stock of feasible moves

The model distinguishes physical admission from a household's preferences
and private readiness. A geographic evidence layer should make an analogous
distinction. This 2024 ACS benchmark separates four quantities: vacant
dwellings, units classified for rent, units of a compatible size, and the
vacancy rate relative to the corresponding rental inventory. None measures
how many households can actually move in a given period.

## National stock and size

[Census ACS B25004](https://data.census.gov/table/ACSDT1Y2024.B25004?q=vacancy)
estimates **14,003,818** vacant housing units, of which **2,800,315** were
classified for rent (20.0%). The other statuses include contracted but not
occupied units, units for sale, seasonal use, and other vacancies. A receiving
rental market cannot treat all those statuses as immediately interchangeable.
The five-to-one count ratio is arithmetic, not evidence that 80% of homes
could never enter the rental market.

Table 2 of the [Census vacancy report](https://www2.census.gov/library/publications/2026/demo/acs-64.pdf)
estimates **701,000** vacant for-rent units with at least three bedrooms, about
one-quarter of all vacant for-rent units. This illustrates one hypothetical
size requirement, not a universal family requirement. Studio vacancy was
8.1% of studio rental inventory versus 4.7% for three-bedroom rentals. The
3.4-percentage-point difference stays positive ([2.9, 3.9]) if both rates
are varied within their own published margins.

Building type and bedroom count are published as separate margins in this
table. Just these rounded inputs allow anywhere from zero to 701,000
three-plus-bedroom multifamily vacancies and zero to 561,600 three-plus-bedroom
detached vacancies. The bounds are sharp given the selected margins: the
report includes both feasible endpoint cross-tabs for each contrast. They are
not survey confidence bounds or claims that the endpoints are plausible
estimates of the true overlap. Other data that directly measure the cross-tab
could narrow them. Multiplying the national bedroom and building shares would
assume independence not supplied by this table.

## Count and rate can disagree by geography

In Census Table 6, metro division counties averaged **1,612** vacant
three-plus-bedroom rentals versus **736** in central metropolitan counties.
But the corresponding average vacancy rates were **4.1%** and **4.8%**:
more counted units in the large markets, yet a smaller fraction of the
matching rental stock. Varying both estimates within their own published
margins, the count difference remains positive (760 to 992) and the rate
difference remains negative (−1.2 to −0.2 percentage points).

A different comparison illustrates why the uncertainty matters. Relative to
micropolitan/nonmetro counties, metro division counties show a higher
all-rentals vacancy rate (5.4% vs. 4.8%) but a lower three-plus rate (4.1% vs.
4.9%). This point-estimate reversal is not uniformly signed across the
separate marginal intervals. The Census county comparisons include only
counties at or above 65,000 people and use averages across counties, not a
pooled market or the experience of an average renter. The intervals used
here are rectangular sensitivity ranges from the published 90% marginal
margins, not simultaneous confidence intervals or formal comparison tests.

Use this benchmark to reject a single fungible housing stock proxy. It
does **not** supply a search arrival rate, price, affordability, landlord
approval threshold, vacancy duration, turnover flow, or policy effect. No
simulator parameter is changed. The [renter search evidence](RENTER_EXIT_OBSTACLES.md)
covers a different population and should not be multiplied into these stocks.

```sh
python -m empirical.rental_capacity.assay
python -m unittest discover -s empirical/tests -p test_rental_capacity.py
```
