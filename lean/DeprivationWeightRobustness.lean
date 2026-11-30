import Lean

namespace DeprivationWeightRobustness

def blend (scale positiveWeight a b : Int) : Int :=
  (scale - positiveWeight) * a + positiveWeight * b

theorem blend_bounds (s w a b lo hi : Int)
    (hw : 0 ≤ w) (hs : w ≤ s)
    (hla : lo ≤ a) (hlb : lo ≤ b) (hah : a ≤ hi) (hbh : b ≤ hi) :
    s * lo ≤ blend s w a b ∧ blend s w a b ≤ s * hi := by
  have hw' : 0 ≤ s - w := by omega
  have l := Int.add_le_add (Int.mul_le_mul_of_nonneg_left hla hw') (Int.mul_le_mul_of_nonneg_left hlb hw)
  have h := Int.add_le_add (Int.mul_le_mul_of_nonneg_left hah hw') (Int.mul_le_mul_of_nonneg_left hbh hw)
  rw [← Int.add_mul, Int.sub_add_cancel] at l
  rw [← Int.add_mul, Int.sub_add_cancel] at h
  exact ⟨l, h⟩

theorem square_bounds (s p q a b c d lo hi : Int)
    (hp : 0 ≤ p) (hps : p ≤ s) (hq : 0 ≤ q) (hqs : q ≤ s)
    (hla : lo ≤ a) (hlb : lo ≤ b) (hlc : lo ≤ c) (hld : lo ≤ d)
    (hah : a ≤ hi) (hbh : b ≤ hi) (hch : c ≤ hi) (hdh : d ≤ hi) :
    s * (s * lo) ≤ blend s p (blend s q a b) (blend s q c d) ∧
      blend s p (blend s q a b) (blend s q c d) ≤ s * (s * hi) := by
  obtain ⟨l1, h1⟩ := blend_bounds s q a b lo hi hq hqs hla hlb hah hbh
  obtain ⟨l2, h2⟩ := blend_bounds s q c d lo hi hq hqs hlc hld hch hdh
  exact blend_bounds s p _ _ _ _ hp hps l1 l2 h1 h2

theorem corner_zero (s a b : Int) : blend s 0 a b = s * a := by
  simp [blend]

theorem corner_full (s a b : Int) : blend s s a b = s * b := by
  simp [blend]

end DeprivationWeightRobustness
