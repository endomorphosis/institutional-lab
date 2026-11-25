import Std.Tactic

namespace AuditBeliefEquilibrium

/-- For a supported public message, compare its posterior to 11/20 by
    cross multiplication. p/d is prior split; l and s share a likelihood scale. -/
def margin (p d l s : Int) : Int := 9 * p * s - 11 * (d - p) * l

/-- r/k is the probability of the entire application bundle (not independent moves). -/
def Resident (m r k : Int) : Prop :=
  0 ≤ r ∧ r ≤ k ∧ (m < 0 → r = 0) ∧ (0 < m → r = k)

/-- g is the scaled split gain net of the split-minus-lawful receipt loss. -/
def Ruler (p d g : Int) : Prop :=
  (0 < p → 0 ≤ g) ∧ (p < d → g ≤ 0)

def Uniform (p d a f z k : Int) : Prop :=
  Resident (margin p d 1 8) a k ∧
  Resident (margin p d 19 12) f k ∧
  Resident (margin p d 20 20) z k ∧
  Ruler p d (8 * k - 7 * (a - f))

/-- Favorable-only likelihoods are (19,12)/31 and (12,19)/31
    for favorable and silence. Adverse is impossible under both actions.
    The scaled net gain is 155k times [(4/5) - (28/31)(z-f)/k]. -/
def Selective (p d f z k : Int) : Prop :=
  Resident (margin p d 19 12) f k ∧
  Resident (margin p d 12 19) z k ∧
  Ruler p d (124 * k - 140 * (z - f))

theorem uniform_margins (p d : Int) :
    margin p d 1 8 = 83 * p - 11 * d ∧
    margin p d 19 12 = 317 * p - 209 * d ∧
    margin p d 20 20 = 20 * (20 * p - 11 * d) := by
  unfold margin
  omega

theorem selective_margins (p d : Int) :
    margin p d 19 12 = 317 * p - 209 * d ∧
    margin p d 12 19 = 3 * (101 * p - 44 * d) := by
  unfold margin
  omega

theorem uniform_characterization (p d a f z k : Int)
    (hd : 0 < d) (hpd : p ≤ d) (hk : 0 < k) :
    Uniform p d a f z k ↔ p = d ∧ a = k ∧ f = k ∧ z = k := by
  obtain ⟨ma, mf, mz⟩ := uniform_margins p d
  simp only [Uniform, ma, mf, mz, Resident, Ruler]
  omega

set_option maxHeartbeats 4000000 in
theorem selective_characterization (p d f z k : Int)
    (hd : 0 < d) (hp : 0 ≤ p) (hpd : p ≤ d) (hk : 0 < k) :
    Selective p d f z k ↔
      (p = d ∧ f = k ∧ z = k) ∨
      (101 * p = 44 * d ∧ f = 0 ∧ 35 * z = 31 * k) ∨
      (317 * p = 209 * d ∧ z = k ∧ 35 * f = 4 * k) := by
  obtain ⟨mf, mz⟩ := selective_margins p d
  simp only [Selective, mf, mz, Resident, Ruler]
  constructor
  · rintro ⟨⟨f0, fk, fn, fp⟩, ⟨z0, zk, zn, zp⟩, gp, gd⟩
    by_cases pe : p = d
    · left
      omega
    · right
      have pi : 0 < p := by
        by_cases pn : 0 < p
        · exact pn
        · have hf : f = 0 := fn (by omega)
          have hz : z = 0 := zn (by omega)
          have hg := gd (by omega)
          omega
      have gain0 : 124 * k - 140 * (z - f) = 0 := by
        have h1 := gp pi
        have h2 := gd (by omega)
        omega
      by_cases lo : 101 * p = 44 * d
      · left
        have hf : f = 0 := fn (by omega)
        omega
      · right
        have zs : z = k := by
          by_cases hn : 101 * p < 44 * d
          · have hz : z = 0 := zn (by omega)
            omega
          · exact zp (by omega)
        by_cases hn : 317 * p < 209 * d
        · have hf : f = 0 := fn (by omega)
          omega
        · by_cases hh : 209 * d < 317 * p
          · have hf : f = k := fp (by omega)
            omega
          · omega
  · rintro (⟨rfl, rfl, rfl⟩ | ⟨lo, rfl, za⟩ | ⟨hi, rfl, fa⟩)
    · omega
    · omega
    · omega

theorem witness_profiles :
    Uniform 1 1 1 1 1 1 ∧ Selective 1 1 1 1 1 ∧
    Selective 44 101 0 31 35 ∧ Selective 209 317 4 35 35 := by
  simp [Uniform, Selective, Resident, Ruler, margin]

end AuditBeliefEquilibrium
