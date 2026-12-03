# Protected account access: regulatory test cases, not collection outcomes

The Lab's [review-deadline fixture](REVIEW_DEADLINE.md) models an invoice reserve. [31 CFR Part 212, July 1, 2025 edition](https://www.govinfo.gov/content/pkg/CFR-2025-title31-vol2/xhtml/CFR-2025-title31-vol2-part212.html), supplies a different, source-defined mechanism: automatic access to a qualifying amount based on posted federal benefit payments. This benchmark reproduces the provision's own examples. It neither implements a bank workflow nor assumes that protected funds are earmarked for bills.

## Regulatory examples and scope

The frozen source is §§ 212.3–.7 and Appendix C. In the covered branch discussed there, the lookback starts at the day before the review and extends back to the corresponding date two months earlier, clamped to the last available day of that month when needed. The fixture uses dates rather than inventing posted transaction timestamps: the earlier date's opening and the later date's closing are the source's business-time boundaries. Appendix C supplies no years; normalized fixture years do not imply an official holiday calendar or audit business-day compliance. In protected-amount example 1, the stated weekdays for April 1 and April 30 are not mutually consistent; the fixture uses only the printed month and day.

The four lookback-only examples end at January 16, September 17, June 30, and October 13 when read in the regulation's reverse-calendar terminology. The five protected-amount examples replay the rule that the protected amount is the smaller of the **balance at review** and the **sum of qualifying deposits**:

| Appendix C protected-amount example | Balance at review | Qualifying deposits | Protected | Excess | Account-holder notice |
|---|---:|---:|---:|---:|---|
| 1. Balance below deposit sum | $1,000 | $2,500 | $1,000 | $0 | No |
| 2. Three deposits | $5,000 | $4,500 | $4,500 | $500 | Yes |
| 3. Intraday withdrawal before review | $5,000 | $3,000 | $3,000 | $2,000 | Yes |
| 4. Benefit posted on review day | $3,000 | $2,000 | $2,000 | $1,000 | Yes |
| 5. Co-owner benefit deposits | $7,000 | $7,000 | $7,000 | $0 | No |

Example 3 uses the balance after the withdrawal, not the $6,000 opening balance. Example 4 includes the review-day benefit in the account balance but not in the lookback sum. Example 5 includes qualifying deposits for both co-owners of that account. Each account is reviewed separately; deposits are not inferred by tracing transfers from another account.

**Applicability is separate from arithmetic.** A qualifying Appendix B notice attached to the order routes to customary procedures under § 212.4, not the special §§ 212.5–.6 procedure. In an account review without qualifying deposits, the § 212.5 branch also routes to customary procedures. The fixture leaves the ultimate protected/collectible amounts unknown on both branches. A zero-balance control assumes a review was supplied; it does not establish a duty to review a zero-balance account. That attached notice is distinct from the § 212.7 notice to the account holder in a qualifying review with positive excess. A duplicate service in the modeled § 212.6 case does not trigger another review; a distinct order can trigger a new one. There is no continuous freeze of later deposits in the modeled same-order branch.

The excess column is an arithmetic residual, not a seizure authorization or actual collection. Appendix C notes state-law actions in some examples; those outcomes are part of the published illustrations, not predicted by the arithmetic. The fixture does not authenticate orders, classify ACH entries from raw records, resolve other exemptions or state law, model fees or enforce notice-clock compliance.

## Lean and evidence boundaries

[Lean](../lean/ProtectedBalance.lean) proves that protected funds and excess partition the balance, and that in the arithmetic branch the account-holder notice condition holds exactly when qualifying deposits are positive and below the account balance. It does not prove legal applicability, calendar correctness, or any bank's behavior. Python replays the normalized regulatory examples and separately labeled branch controls.

**Empirical evidence:** none added. These examples anchor the *rules* of a specific access mechanism, not its prevalence, implementation, or effect on service deadlines, household welfare, or governance.

## Reproduce

The report uses manually normalized inputs from the pinned source; the optional flag verifies the source file's exact bytes, not the transcription. From the repository root:

```sh
python3 -m institutional_lab.protected_balance --verify-source /path/to/part212.html \
  | diff -u validation/protected_balance/report.json -
python3 -m unittest discover -s tests -p test_protected_balance.py -v
```
