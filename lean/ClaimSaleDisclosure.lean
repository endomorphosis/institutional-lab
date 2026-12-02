import Std

/-! Common scaled integer exposure weights. The probabilities, risk-neutral
price rule and commitment are model premises, not institutional facts. -/
namespace ClaimSaleDisclosure

def seller (gain retained disclosed pooled dividend quote : Int) : Int :=
  gain + retained * dividend + disclosed * dividend + pooled * quote

def buyer (disclosed pooled dividend quote : Int) : Int :=
  (disclosed + pooled) * dividend - (disclosed * dividend + pooled * quote)

theorem pooled_quote_cancels (gain retained disclosed pooled high low quote : Int) :
    seller gain retained disclosed pooled low quote -
      seller 0 retained disclosed pooled high quote =
      gain - (retained + disclosed) * (high - low) := by
  unfold seller
  simp [Int.add_mul, Int.mul_sub]
  omega

theorem sale_conserves_value (gain retained disclosed pooled dividend quote : Int) :
    seller gain retained disclosed pooled dividend quote +
      buyer disclosed pooled dividend quote =
      gain + (retained + disclosed + pooled) * dividend := by
  unfold seller buyer
  simp [Int.add_mul]
  omega

theorem weak_restraint_iff (gain retained disclosed pooled high low quote : Int) :
    seller gain retained disclosed pooled low quote ≤
      seller 0 retained disclosed pooled high quote ↔
      gain ≤ (retained + disclosed) * (high - low) := by
  have h := pooled_quote_cancels gain retained disclosed pooled high low quote
  omega

end ClaimSaleDisclosure
