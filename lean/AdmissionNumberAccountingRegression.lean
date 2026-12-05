import AdmissionNumberAccounting

open AdmissionNumberAccounting

-- Synthetic: a target-exceeding destination plus a destination with spare target.
def sampleRows : List Row := [⟨4, 6⟩, ⟨8, 3⟩]

example :
    total Row.target sampleRows = 12 ∧ total Row.allocated sampleRows = 9 ∧
    total remaining sampleRows = 5 ∧ total excess sampleRows = 2 ∧
    total minimumCap sampleRows = 14 := by decide

-- Pooled totals fit the nominal target; keeping the existing destination
-- assignments at every target requires adding two to the first cap.
example : total Row.allocated sampleRows ≤ total Row.target sampleRows := by decide
example : ¬ (minimumCap ⟨4, 6⟩ ≤ 5) := by decide
