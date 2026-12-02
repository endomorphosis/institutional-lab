import Std

namespace ClaimSaleWarranty

def paid (bond shortfall : Int) : Int := min bond shortfall

def residual (bond shortfall : Int) : Int := shortfall - paid bond shortfall

-- Cash totals are scaled for the masses assigned to silence.
def gap (base shortfall bond silentWeight : Int) : Int :=
  base + residual bond shortfall * silentWeight

theorem funded_bound (bond shortfall : Int) (hb : 0 ≤ bond) (hs : 0 ≤ shortfall) :
    0 ≤ paid bond shortfall ∧ paid bond shortfall ≤ bond ∧ paid bond shortfall ≤ shortfall := by
  unfold paid
  omega

theorem transfer_conserves (seller buyer bond shortfall : Int) :
    (seller - paid bond shortfall) + (buyer + paid bond shortfall) = seller + buyer := by
  omega

theorem gap_decreases (base shortfall old next silentWeight : Int)
    (h : old ≤ next) (w : 0 ≤ silentWeight) :
    gap base shortfall next silentWeight ≤ gap base shortfall old silentWeight := by
  have hr : residual next shortfall ≤ residual old shortfall := by
    unfold residual paid
    omega
  exact Int.add_le_add_left (Int.mul_le_mul_of_nonneg_right hr w) base

theorem full_cover (base shortfall bond silentWeight : Int) (h : shortfall ≤ bond) :
    gap base shortfall bond silentWeight = base := by
  have hp : paid bond shortfall = shortfall := by unfold paid; omega
  simp [gap, residual, hp]

-- Seller bases include retained dividend, private gain, and indemnity outflow.
def seller (base revealed silence revealedPrice silentPrice : Int) : Int :=
  base + revealed * revealedPrice + silence * silentPrice

theorem endpoint_accounting (r e vr sr ve se high low bond : Int) :
    let lowBundle := low + paid bond (high-low)
    let full := seller e ve se lowBundle lowBundle - seller r vr sr high high
    seller e ve se lowBundle high - seller r vr sr high high =
        gap full (high-low) bond se ∧
      seller e ve se lowBundle lowBundle - seller r vr sr high lowBundle =
        gap full (high-low) bond sr := by
  simp only [seller, gap, residual, Int.mul_sub, Int.mul_add, Int.sub_mul, Int.mul_comm]
  omega

end ClaimSaleWarranty
