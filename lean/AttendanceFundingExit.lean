import Std
set_option autoImplicit false

/-! Exact statements about an idealized attendance rule, not cash, law or software refinement. -/
namespace AttendanceFundingExit

/-- All funded units scaled by three. Input history is actual attendance, oldest first. -/
def funded3 (a b c now : Int) : Int := max (3*now) (max (3*c) (a+b+c))

def four (a b c w x y z : Int) : List Int :=
  [funded3 a b c w, funded3 b c w x, funded3 c w x y, funded3 w x y z]

theorem covers_current (a b c now : Int) : 3*now ≤ funded3 a b c now :=
  Int.le_max_left _ _

theorem monotone (a b c now a' b' c' now' : Int)
    (ha : a ≤ a') (hb : b ≤ b') (hc : c ≤ c') (hn : now ≤ now') :
    funded3 a b c now ≤ funded3 a' b' c' now' := by
  unfold funded3
  apply Int.max_le.mpr
  constructor
  · exact Int.le_trans (by omega) (Int.le_max_left _ _)
  · apply Int.max_le.mpr
    constructor
    · exact Int.le_trans (by omega)
        (Int.le_trans (Int.le_max_left _ _) (Int.le_max_right _ _))
    · exact Int.le_trans (by omega)
        (Int.le_trans (Int.le_max_right _ _) (Int.le_max_right _ _))

theorem flat (n : Int) : funded3 n n n n = 3*n := by
  have h : n+n+n = 3*n := by omega
  simp [funded3, h]

theorem permanent_rolling (n d : Int) (hd : 0 ≤ d) :
    four n n n (n-d) (n-d) (n-d) (n-d) =
      [3*n, 3*n-d, 3*n-2*d, 3*(n-d)] := by
  have h0 : funded3 n n n (n-d) = 3*n := by
    unfold funded3
    rw [show n+n+n = 3*n by omega, Int.max_self, Int.max_eq_right (by omega)]
  have h1 : funded3 n n (n-d) (n-d) = 3*n-d := by
    unfold funded3
    rw [Int.max_eq_right (by omega : 3*(n-d) ≤ n+n+(n-d)), Int.max_eq_right (by omega)]
    omega
  have h2 : funded3 n (n-d) (n-d) (n-d) = 3*n-2*d := by
    unfold funded3
    rw [Int.max_eq_right (by omega : 3*(n-d) ≤ n+(n-d)+(n-d)), Int.max_eq_right (by omega)]
    omega
  simp [four, h0, h1, h2, flat]

theorem pulse_rolling (n d : Int) (hd : 0 ≤ d) :
    four n n n (n-d) n n n = [3*n, 3*n, 3*n, 3*n] := by
  have h0 : funded3 n n n (n-d) = 3*n := by
    unfold funded3
    rw [show n+n+n = 3*n by omega, Int.max_self, Int.max_eq_right (by omega)]
  have h1 : funded3 n n (n-d) n = 3*n := by
    unfold funded3
    rw [Int.max_eq_left (Int.max_le.mpr ⟨by omega, by omega⟩)]
  have h2 : funded3 n (n-d) n n = 3*n := by
    unfold funded3
    rw [Int.max_eq_left (Int.max_le.mpr ⟨by omega, by omega⟩)]
  have h3 : funded3 (n-d) n n n = 3*n := by
    unfold funded3
    rw [Int.max_eq_left (Int.max_le.mpr ⟨by omega, by omega⟩)]
  simp [four, h0, h1, h2, h3]

/-- PV on a scaled loss list for discounts 1 and 1/2.
At 1/2 use a common denominator of eight, before undoing the scale of three. -/
def unitSum (l : List Int) : Int := l.sum
def half8 (l : List Int) : Int :=
  8*l[0]! + 4*l[1]! + 2*l[2]! + l[3]!

def bufferedLoss3 : List Int := (four 100 100 100 99 99 99 99).map (300 - ·)
def currentLoss3 : List Int := ([99,99,99,99] : List Int).map (300 - 3*·)

theorem permanent_scaled_pv :
    unitSum bufferedLoss3 = 6 ∧ half8 bufferedLoss3 = 11 ∧
    half8 currentLoss3 = 45 := by decide

/-- Undiscounted margin scaled by six, given a gain in half-units.
A successful exit has equal loss on either destination. With a short
deadline only the equiprobable C success branch settles. -/
def full6 (gain2 : Int) (live : Bool) : Int :=
  3*gain2 - (if live then 2 else 1)*unitSum bufferedLoss3

theorem deadline_reversal_and_tie :
    0 < full6 3 false ∧ full6 3 true < 0 ∧ full6 4 true = 0 := by decide

/-- At δ=1/2, live fallback and gain 3/2, margins scaled by 24. -/
theorem discount_reversal :
    (36 : Int) - half8 currentLoss3 < 0 ∧ 0 < (36 : Int) - half8 bufferedLoss3 := by decide

end AttendanceFundingExit
