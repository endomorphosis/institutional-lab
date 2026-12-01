import ArchigosReturnClock

namespace ArchigosReturnClock

private def index : Spell := ⟨1, 2, 7, 20, true⟩

example : priorCount index
    [⟨1, 2, 0, 7, true⟩, ⟨1, 2, 0, 6, false⟩, ⟨1, 2, 0, 8, true⟩,
     ⟨1, 2, 7, 7, true⟩, ⟨2, 2, 0, 4, true⟩, ⟨1, 3, 0, 4, true⟩] = 1 := by
  decide

example (future : List Spell) (h : ∀ r ∈ future, index.startDay ≤ r.startDay) :
    priorCount index (index :: future) = 0 := by
  simpa [priorCount, eligible, index] using append_current_or_future index [index] future h

end ArchigosReturnClock
