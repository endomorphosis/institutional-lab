import CommitmentVintageCliff

namespace CommitmentVintageCliff

def transferred : List Entry :=
  [⟨2024, 1079657748⟩, ⟨2025, 1121507024⟩]

example : recoverable 2026 transferred = 2201164772 := by decide
example : recoverable 2027 transferred = 1121507024 := by decide
example : recoverable 2028 transferred = 0 := by decide
example : atDeadline 2026 transferred = 1079657748 := by decide
example (amount : Nat) : recoverable 2026 [⟨2023, amount⟩] = 0 :=
  no_later_reentry _ _ (by decide : 2023 + 2 < 2026)

end CommitmentVintageCliff
