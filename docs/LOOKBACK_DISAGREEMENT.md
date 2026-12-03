# Protected balances when source instructions disagree

The [Part 212 examples](PROTECTED_BALANCE_FIXTURES.md) test one federal rule. This follow-up tests whether a model keeps distinct instructions distinct, even when one source cites the other. A rules-based review mechanism should be able to flag that disagreement rather than treat a release or hold as mechanically established.

| Pinned text | Month anchor for the earlier endpoint | March 1, 2027 review: earlier endpoint |
|---|---|---|
| [31 CFR 212.3, July 1, 2025 edition](https://www.govinfo.gov/content/pkg/CFR-2025-title31-vol2/xhtml/CFR-2025-title31-vol2-part212.html) | Two months before the day preceding review | December 28, 2026 |
| [ORS 18.785(2)(d), 2025 edition](https://www.oregonlegislature.gov/bills_laws/ors/ors018.html) | Two months before the month of review, using the preceding day's day number | January 28, 2027 |
| [ORS 18.838, prescribed instructions, paragraph (4)](https://www.oregonlegislature.gov/bills_laws/ors/ors018.html) | Describes the federal-style previous-day anchor while citing ORS 18.785(2)(d) | December 28, 2026 |

All three use February 28 as the later endpoint in chronological order and clamp to the last day when the target day does not exist. The federal text describes the window in reverse chronological order and specifies opening and closing of business at the endpoints. These date-level fixtures do not infer intraday transaction timing. The conflicting Oregon wordings also appear in [2024 Oregon Laws chapter 100, §§ 10 and 15](https://www.oregonlegislature.gov/bills_laws/lawsstatutes/2024orLaw0100.pdf). This is a source-text comparison, not a conclusion about how a court or financial institution resolves the texts.

## Model results

In the synthetic March 1 case, one account contains $5,000 at both clocks and has an identifiable federal benefit payment of $3,500 on January 15. Under the federal calculation $3,500 is protected. The Oregon ordinary-branch calculation gives $2,600 under the literal window and $3,500 under the prescribed form's date interpretation. These two state calculations use the same balance and source-defined base; only the lookback changes. Keeping the applicable federal protection can mask the disagreement in the modeled floor without resolving it. Section 212.9 preserves compatible higher state protection; it is not a license to add overlapping floors. A federal review without qualifying deposits goes to customary procedures and does not supply a zero-dollar determination of other protections. The workers’ compensation control changes the payment to an Oregon-listed but not Part 212 benefit. The Oregon readings still produce $2,600 and $3,500; the federal floor is reported as unknown in the customary branch. A February 15 payment produces equal state amounts despite the different windows; a March 2 review yields equal windows. Neither control erases the source disagreement in the first-of-month case.

The [Oregon Judicial Department table](https://www.courts.oregon.gov/Documents/Base-Protected-Account-Balance-Exemption-Adjustments-Table.pdf) changes the base from $2,500 to $2,600 on July 1, 2025, keeps it at $2,600 on July 1, 2026, and does not specify the later amount from July 1, 2027. The fixture accepts a supplied garnishment applicability date keyed to the table's issued-or-in-effect wording, not the review date by default. It does not adjudicate an order spanning an adjustment date.

Only the ordinary one-account branch is modeled. No special federal notice or support or restitution attestation is assumed. ORS 18.785(2)(c) cross-references (2)(a)(C) although the ordinary total computation appears in (2)(a)(D); the supplied branch does not resolve that cross-reference. Different effective and review-time balances, multi-account allocation, unknown payment type, additional exemptions, and amounts delivered or collected are outside scope. For custom fixtures, any deposit counted by an Oregon reading is assumed eligible at effective garnishment time. Equal balance numbers alone cannot establish this, because intervening credits and debits could offset. No outcome here is an instruction to garnish or release money.

## Formal and empirical boundaries

[Lean](../lean/LookbackDisagreement.lean) proves three arithmetic properties for fixed inputs: a larger qualifying deposit total cannot reduce the capped state floor; a strict increase requires the longer-window total to exceed the shorter/base maximum and the balance to leave room; and capping a maximum of nested amounts equals taking their maximum after separately capping them. The theorems do not verify a calendar implementation, payment classification, statutory applicability, or precedence. Concrete fixture amounts are separately checked.

**Empirical evidence added: none.** Frozen authorities specify wording and a dated amount. Synthetic ledger inputs exhibit a potential interpretation and measurement gap; they do not estimate observed access, implementation errors, collection, outcomes for households, or any regime comparison.

## Reproduce

From the repository root, with the three pinned files downloaded as `federal.xhtml`, `or18.html`, and `or-table.pdf`:

```sh
python3 -m institutional_lab.oregon_protected_windows --verify-source-dir /path/to/sources \
  | diff -u validation/oregon_protected_windows/report.json -
python3 -m unittest discover -s tests -p test_oregon_protected_windows.py -v
```

The verifier checks exact source bytes; the fixtures are manually derived from the cited provisions.
