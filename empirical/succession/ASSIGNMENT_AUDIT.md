# Ex ante enactment versus retrospectively confirmed turnover

The [published study](https://gup.ub.gu.se/file/135245), p. 443, dates a codified succession rule to the adopting reign if the first turnover follows the rule and the successor is not deposed in year one. It is important to distinguish the legal enactment date from this retrospective test for whether the law took effect. Alternative de facto codings, other specifications, and later reigns are separate.

This synthetic audit tracks the **first successor only** and exposes three different outcomes for an enacted rule: confirmed, failed, or not yet observed well enough to classify. Only the enactment flag is available in advance. Missing follow-up is never silently counted as survival or relegated to a control group.

In the eight-turnover fixture, ex ante enactment and non-enactment both have one first-year deposition out of four, but the retrospectively confirmed subset has zero out of two. Lean verifies that the event count in any confirmed group is zero under the declared definition. That zero is enforced by the label, not produced by any protective mechanism. It is possible for the observed gap to be entirely a selection artifact **for that narrowly defined comparison**. It does not quantify bias in the paper's Cox models, which use more reigns, or show that the historical association is spurious. It also does not measure the behavior of any simulator.

For a prospective simulator comparison, freeze the treatment by rule at enactment, record whether the actual turnover follows it as a distinct intermediate outcome, record deposition as a terminal event, and report denominators and missing follow-up. Report the retrospective label only as a diagnostic, not as the treatment for the same successor's early removal. For the published descriptive counts and their limits see [the deposition target](DEPOSITION_TARGET.md).

Reproduce: `python3 -m empirical.succession.assignment`.
