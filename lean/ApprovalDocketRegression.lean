import ApprovalDocket

open ApprovalDocket

-- Two synthetic listed amounts: both on the docket, only one with an early vote.
def sample : List Row := [⟨6, some 1⟩, ⟨4, some 5⟩]

example :
    total (approvedAmount 1) sample = 6 ∧ total (otherAmount 1) sample = 4 ∧
    total (approvedAmount 5) sample = 10 := by decide

example : approvedAmount 20 ⟨17, none⟩ = 0 := by decide
