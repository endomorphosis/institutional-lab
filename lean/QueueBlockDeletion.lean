import Std

namespace QueueBlockDeletion

/-- Positive after omitting each block iff no one block is as large as the total. -/
theorem all_omissions_positive (total : Int) (deltas : List Int) :
    (∀ d ∈ deltas, 0 < total - d) ↔ (∀ d ∈ deltas, d < total) := by
  constructor <;> intro h d hd <;> have hh := h d hd <;> omega

theorem all_omissions_negative (total : Int) (deltas : List Int) :
    (∀ d ∈ deltas, total - d < 0) ↔ (∀ d ∈ deltas, total < d) := by
  constructor <;> intro h d hd <;> have hh := h d hd <;> omega

end QueueBlockDeletion
