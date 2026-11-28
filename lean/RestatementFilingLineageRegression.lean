import RestatementFilingLineage

open RestatementFilingLineage

-- Calendar-day offsets from the Lesaka original filing.
private def original : Cover := ⟨0, some true⟩
private def amendment : Cover := ⟨128, some false⟩

example : positiveBy 128 [amendment] = false := by decide
example : positiveBy 128 [original, amendment] = true := by decide
example : positiveBy (-1) [original, amendment] = false := by decide
