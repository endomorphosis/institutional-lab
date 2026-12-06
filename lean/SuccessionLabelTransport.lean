import Std

/-! Arithmetic for paired binary score intervals and a strict training embargo.
No statistical or archive-identification claims. -/
namespace SuccessionLabelTransport

def minTotal (rows : List (Int × Int)) : Int :=
  (rows.map (fun x => min x.1 x.2)).sum

def maxTotal (rows : List (Int × Int)) : Int :=
  (rows.map (fun x => max x.1 x.2)).sum

-- One outcome per row; resolved rows can repeat the same score twice.
def Attainable : List (Int × Int) → Int → Prop
  | [], s => s = 0
  | x :: xs, s => ∃ a t : Int, (a = x.1 ∨ a = x.2) ∧ Attainable xs t ∧ s = a + t

theorem paired_total_bounded (rows : List (Int × Int)) (s : Int)
    (h : Attainable rows s) : minTotal rows ≤ s ∧ s ≤ maxTotal rows := by
  induction rows generalizing s with
  | nil =>
    change s = 0 at h
    subst s
    simp [minTotal, maxTotal]
  | cons x xs ih =>
    obtain ⟨a, t, ha, ht, hs⟩ := h
    obtain ⟨hlo, hhi⟩ := ih t ht
    have h1 : min x.1 x.2 ≤ a := by
      rcases ha with h | h
      · rw [h]; exact Int.min_le_left _ _
      · rw [h]; exact Int.min_le_right _ _
    have h2 : a ≤ max x.1 x.2 := by
      rcases ha with h | h
      · rw [h]; exact Int.le_max_left _ _
      · rw [h]; exact Int.le_max_right _ _
    simp only [minTotal, maxTotal, List.map_cons, List.sum_cons]
    change min x.1 x.2 + minTotal xs ≤ s ∧ s ≤ max x.1 x.2 + maxTotal xs
    omega

theorem paired_endpoints_attainable (rows : List (Int × Int)) :
    Attainable rows (minTotal rows) ∧ Attainable rows (maxTotal rows) := by
  induction rows with
  | nil => simp [Attainable, minTotal, maxTotal]
  | cons x xs ih =>
    have hmin : min x.1 x.2 = x.1 ∨ min x.1 x.2 = x.2 := by
      by_cases h : x.1 ≤ x.2
      · exact Or.inl (Int.min_eq_left h)
      · exact Or.inr (Int.min_eq_right (Int.le_of_lt (Int.lt_of_not_ge h)))
    have hmax : max x.1 x.2 = x.1 ∨ max x.1 x.2 = x.2 := by
      by_cases h : x.1 ≤ x.2
      · exact Or.inr (Int.max_eq_right h)
      · exact Or.inl (Int.max_eq_left (Int.le_of_lt (Int.lt_of_not_ge h)))
    exact ⟨⟨_, _, hmin, ih.1, rfl⟩, ⟨_, _, hmax, ih.2, rfl⟩⟩

theorem cutoff_embargo (accession bins cutoff testYear scoreYear : Nat)
    (hAge : scoreYear ≤ accession + (bins - 1))
    (hTrain : accession + (bins - 1) < cutoff) (hTest : cutoff ≤ testYear) :
    scoreYear < testYear := by
  omega

end SuccessionLabelTransport
