import Std

namespace SecFairFundCustody

/-- Two balanced stocks imply the signed payout variance. All amounts use a
common integer unit. No interpretation is attached to input differences. -/
theorem signed_payment_bridge (plan authorization reserve receipt earnings paid expense residual : Int)
    (planned : plan = authorization + reserve)
    (closed : receipt + earnings = paid + expense + residual) :
    paid - authorization = (receipt + earnings - plan) - (expense - reserve) - residual := by
  omega

/-- With both balances known, the arithmetic bridge identifies the payout
difference, but not any underlying receipt's source allocation. -/
theorem lower_payout_iff (plan authorization reserve resources paid expense residual : Int)
    (planned : plan = authorization + reserve)
    (closed : resources = paid + expense + residual) :
    paid < authorization ↔ resources - plan < expense - reserve + residual := by
  omega

end SecFairFundCustody
