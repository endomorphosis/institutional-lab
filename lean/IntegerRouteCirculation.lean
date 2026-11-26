import Lean

namespace IntegerRouteCirculation

structure Routes where
  ab : Int
  ba : Int
  bc : Int
  cb : Int
  ca : Int
  ac : Int

def nonnegative (r : Routes) : Prop :=
  0 ≤ r.ab ∧ 0 ≤ r.ba ∧ 0 ≤ r.bc ∧ 0 ≤ r.cb ∧ 0 ≤ r.ca ∧ 0 ≤ r.ac

def balanced (r : Routes) : Prop :=
  r.ab + r.ac = r.ba + r.ca ∧ r.ba + r.bc = r.ab + r.cb

def gross (r : Routes) : Int := r.ab + r.ba + r.bc + r.cb + r.ca + r.ac

def score (r : Routes) : Int := r.ab + r.bc + r.ca - (r.ba + r.cb + r.ac)

-- A balanced table's diagonals can fill each site's unchanged stock.
def fits (r : Routes) (a b c : Int) : Prop :=
  r.ab + r.ac ≤ a ∧ r.ba + r.bc ≤ b ∧ r.ca + r.cb ≤ c

theorem necessary_lattice (r : Routes) (hn : nonnegative r) (hb : balanced r) :
    ∃ k q : Int, 0 ≤ q ∧ score r = 3 * k ∧ gross r = 3 * max k (-k) + 2 * q := by
  rcases hn with ⟨hab, hba, hbc, hcb, hca, hac⟩
  rcases hb with ⟨ha, hb⟩
  let k := r.ab - r.ba
  have e1 : r.bc - r.cb = k := by dsimp [k]; omega
  have e2 : r.ca - r.ac = k := by dsimp [k]; omega
  have eq : r.ab - r.ba = k := rfl
  by_cases hk : 0 ≤ k
  · refine ⟨k, r.ba + r.cb + r.ac, ?_⟩
    have hm : max k (-k) = k := by rw [Int.max_def]; split <;> omega
    unfold score gross
    rw [hm]
    omega
  · refine ⟨k, r.ab + r.bc + r.ca, ?_⟩
    have hm : max k (-k) = -k := by rw [Int.max_def]; split <;> omega
    unfold score gross
    rw [hm]
    omega

theorem sufficient_with_slack (a b c g k q : Int)
    (hq : 0 ≤ q) (hg : g = 3 * max k (-k) + 2 * q)
    (ha : g ≤ a) (hb : g ≤ b) (hc : g ≤ c) :
    ∃ r : Routes, nonnegative r ∧ balanced r ∧ fits r a b c ∧ gross r = g ∧
      score r = 3 * k := by
  by_cases hk : 0 ≤ k
  · have hm : max k (-k) = k := by rw [Int.max_def]; split <;> omega
    refine ⟨⟨k + q, q, k, 0, k, 0⟩, ?_⟩
    rw [hm] at hg
    simp only [nonnegative, balanced, fits, gross, score]
    omega
  · have hm : max k (-k) = -k := by rw [Int.max_def]; split <;> omega
    refine ⟨⟨q, -k + q, 0, -k, 0, -k⟩, ?_⟩
    rw [hm] at hg
    simp only [nonnegative, balanced, fits, gross, score]
    omega

theorem exact_support (a b c g v : Int) (ha : g ≤ a) (hb : g ≤ b) (hc : g ≤ c) :
    (∃ r : Routes, nonnegative r ∧ balanced r ∧ fits r a b c ∧ gross r = g ∧ score r = v) ↔
    (∃ k q : Int, 0 ≤ q ∧ v = 3 * k ∧ g = 3 * max k (-k) + 2 * q) := by
  constructor
  · rintro ⟨r, hn, hbal, _, hg, hv⟩
    rw [← hg, ← hv]
    exact necessary_lattice r hn hbal
  · rintro ⟨k, q, hq, rfl, hg⟩
    exact sufficient_with_slack a b c g k q hq hg ha hb hc

end IntegerRouteCirculation
