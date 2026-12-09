# Run 503: freeze the portability administrative-fee comparison

Parent `149f78d4f89ab777575b15424528ceba4c11f506`. Add a separate
accounting layer to recurring voucher portability, which intentionally
covered rent subsidy (HAP) only. Do not edit the existing HAP fixture,
change model defaults, or use this as a fit of departure behavior.

- Transcribe the October CY 2026 HUD portability guidance, both pages.
  Preserve published vs estimated factor status. Review the first-day
  unit boundary and the bilateral agreement exception in §982.355(e)(3).
  Tabulated months label the source factor, not the date a given pair
  implemented it. Scope is regular HCV, default terms, known two-party
  roles, and one audited unit-month. No absorbing-agency HUD funding,
  exceptions, portfolio aggregation, or retroactive invoice reconstruction.
- Represent exact nonnegative cents and exact proration. The reference
  policy factor is explicit. Round the final result half up to cents for
  this replay, expose the unrounded amount and avoid asserting the source
  establishes all production rounding rules. Verify the printed example.
- Calculate default scheduled fee separately from independently recorded
  inter-agency credit through a stated cutoff. Missing cash evidence is
  not a zero receipt. A confirmed zero receipt remains zero. An observed
  credit can differ from the schedule and is not inferred from that schedule.
  Do not treat receipt as available treasury, period profit, or resource cost.
  With missing billing/first-day coverage, report the unknown scheduled fee
  except where other known evidence rules that fee out.
- Controls: use HUD's illustrative $60.59/$42.05 pair and same-month
  factors January, April and December as factor scenarios, not a local
  agency panel. Overlay one explicitly hypothetical processing expense of
  $36 and hold HAP and placement fixed; compare assumed full settlement
  against no observed settlement. Add $30 origin-rate, swapped roles,
  a cap tie, zero fee, first-day ineligible, absorption, unknown coverage,
  and above/below-schedule receipts. Internally balance the paired transfer
  and report only the isolated fee and processing lines.
- Independently replay the printed and modeled calculations. Lean should
  verify scaled caps, no fee on false eligibility, no inference from
  schedule to cash, and cancellation of the paired transfer. No effect on
  actual lease-ups, administration spending, welfare, or regime performance.
