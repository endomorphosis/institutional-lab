import ParcelSelectiveReimbursement

open ParcelSelectiveReimbursement

-- Dollar elevenths: gross gain 240; two losses of 120 each.
example : initiatorNet 240 [⟨120, 120⟩, ⟨120, 0⟩] = 120 := by decide
example : combinedTax 240 [⟨120, 120⟩, ⟨120, 0⟩] = 0 := by decide
example : initiatorNet 240 [⟨120, 120⟩, ⟨120, 120⟩] = 0 := by decide
-- Slack case: new tax 220 elevenths still reaches initiator under full reimbursement.
example : initiatorNet 380 [⟨80, 80⟩, ⟨80, 80⟩] = 220 := by decide
