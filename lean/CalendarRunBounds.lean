import Std

namespace CalendarRunBounds

/-- Split a regular calendar at each negative day. Empty blocks are allowed
at either end or between negative days. -/
def totalDays : List Nat → Nat
  | [] => 0
  | x :: xs => x + totalDays xs

def capped (limit : Nat) : List Nat → Prop
  | [] => True
  | x :: xs => x ≤ limit ∧ capped limit xs

theorem run_capacity (xs : List Nat) (limit : Nat) (h : capped limit xs) :
    totalDays xs ≤ xs.length * limit := by
  induction xs with
  | nil => simp [totalDays]
  | cons x xs ih =>
    simp only [capped] at h
    simp only [totalDays, List.length_cons, Nat.add_mul, Nat.one_mul]
    exact Nat.add_le_add h.1 (ih h.2) |> fun bound => by simpa [Nat.add_comm] using bound

/-- Every count up to capacity can be placed in the slots. The zero-length
slots are genuine empty gaps between adjacent negative days. -/
theorem place_blocks (slots limit days : Nat) (h : days ≤ slots * limit) :
    ∃ xs : List Nat, xs.length = slots ∧ totalDays xs = days ∧ capped limit xs := by
  induction slots generalizing days with
  | zero =>
    have hd : days = 0 := by simpa using h
    exact ⟨[], rfl, by simpa [totalDays] using hd.symm, trivial⟩
  | succ slots ih =>
    have hsplit : days ≤ slots * limit + limit := by simpa [Nat.succ_mul] using h
    have htail : days - min days limit ≤ slots * limit := by omega
    obtain ⟨xs, hlen, htotal, hcap⟩ := ih (days - min days limit) htail
    refine ⟨min days limit :: xs, by simp [hlen], ?_, ⟨Nat.min_le_right .., hcap⟩⟩
    simp only [totalDays, htotal]
    omega

/-- With z negative days, there are z+1 run slots. A calendar can avoid
a run above a given cap precisely when those slots have enough capacity. -/
theorem calendar_run_cap_iff (days zeros limit : Nat) :
    (∃ xs : List Nat, xs.length = zeros + 1 ∧ totalDays xs = days ∧ capped limit xs) ↔
      days ≤ (zeros + 1) * limit := by
  constructor
  · rintro ⟨xs, hslots, hdays, hcap⟩
    simpa [hslots, hdays] using run_capacity xs limit hcap
  · exact place_blocks (zeros + 1) limit days

end CalendarRunBounds
