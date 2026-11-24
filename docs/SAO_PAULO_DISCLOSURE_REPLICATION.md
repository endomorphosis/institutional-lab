# São Paulo: randomized disclosure and electoral response

This is an external evidence check for the accountability model, not a
constitutional-regime comparison. The [São Paulo field study by de Figueiredo,
Hidalgo and Kasahara](https://doi.org/10.1017/S0007123421000727) randomly
assigned precincts within matched pairs to receive or not receive fliers
about one of two candidates before the 2008 mayoral runoff. Each candidate
had a separate experiment of 100 matched pairs (200 precincts). Unlike the
[Indonesia audit-coverage comparison](AUDIT_MONITORING_BENCHMARK.md), this
intervention changed dissemination of existing information, not audit
coverage, detection or prosecution. It was not a random assignment of the
underlying misconduct, candidate identity or message content.

The analysis re-estimates the field portions of Tables 1 and 2 from the
authors' [Dataverse V1 deposit](https://doi.org/10.7910/DVN/PQ4JEZ).
It uses the archived candidate-specific samples, equal matched-pair
differences, and the authors' adjustment for pair fixed effects, 2004 PT
vote share and registered voter count with HC2 standard errors. This is a
reanalysis of the deposit, not independent verification of ballot records.
It does not use the survey microdata or publish any row-level archive data.

| Flier subject and outcome | Paired ITT, pp (SE) | Adjusted, pp (SE) |
| --- | ---: | ---: |
| Suplicy (challenger), own share of ballots cast | −2.575 (1.995) | −2.553 (.931) |
| Suplicy, turnout | −1.784 (.463) | −1.816 (.453) |
| Kassab (incumbent), own share of ballots cast | +1.853 (1.866) | +1.453 (.994) |
| Kassab, turnout | +.124 (.420) | +.028 (.407) |

The adjusted normal 95% interval for Suplicy's share is [−4.38, −.73] pp;
the unadjusted interval includes zero. Kassab's adjusted interval is
[−.49, +3.40] pp, not evidence of a precisely zero response. These are
separate arm-versus-control estimates; their differing precision does
not itself test whether the two effects differ. The deposit log reports
Suplicy's unadjusted turnout as −1.8 pp, consistent with the recalculation;
the final article prints −1.9 in Table 1. The adjusted turnout estimate
rounds to the article's −1.8 pp. The deposit's definition of the published
spoiled-ballot outcome is blank ballots divided by registered voters;
null ballots are kept separate.

## Data audit: do not infer individual vote switching

If the vote-share, turnout and blank/null columns represent one coherent
ballot ledger, then for each precinct the two candidate shares times
turnout, plus the blank and null ballots per registered voter, should
sum to turnout. In the Suplicy sample that check fails beyond floating
point tolerance in 97 of 100 treated rows and 4 of 100 control rows.
For 68 treated and 3 control rows the discrepancy exceeds 1 percentage
point of registered voters. In the Kassab sample there is one discrepant
row per assignment arm. The cause is not established here. The analysis
retains the source rows and outcomes to reproduce the archive analysis;
it does not reconstruct vote counts from the inconsistent columns,
filter those rows, attribute the discrepancy to misconduct, or assert
that the article used exactly the archived columns.

Even a reconciled precinct ledger would not link individual votes to
turnout decisions or prove that disclosure turned votes into abstention
rather than switching. The reported outcomes also are not proof that
hypothetical owners expect a particular office-loss probability.
Institutional Lab should record signal dissemination, turnout and
retention as separate outcomes, with election-specific response rather
than a single penalty triggered by every public finding.

## Reproduce

The reference run used Python, NumPy and the optional reader
`rdata==1.0.0`. The
[archived RData file](https://dataverse.harvard.edu/api/access/datafile/5256832)
is checked against its SHA-256 before parsing. Once downloaded:

```sh
python -m empirical.audit_monitoring.sao_paulo_disclosure SPexperiment_data.RData
```

The checked-in JSON records the raw-file pin, matched estimates and
assignment-stratified ballot identity checks.
