import SplitCustodyObservation
open SplitCustodyObservation
open SplitCustodyObservation.Status

example : joinEvidence confirmed unknown = unknown := by decide
example : joinEvidence unknown disconfirmed = disconfirmed := by decide
example : continuity [confirmed, unknown, confirmed] = unknown := by decide
example : continuity [confirmed, disconfirmed, confirmed] = disconfirmed := by decide
example : continuity [confirmed, confirmed, confirmed] = confirmed := by decide
