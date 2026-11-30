import Std

namespace CappedFiscalClearing

-- A cut with capacity strictly below obligations is an infeasibility witness.
-- When its only reserve-dependent term is the opening arc, a lower opening
-- reserve cannot make that same cut feasible.
theorem smaller_opening_fails (fixed tested opening obligations : Int)
    (hsmall : opening ≤ tested) (hcut : fixed + tested < obligations) :
    fixed + opening < obligations := by omega

theorem all_paid_needs_opening (fixed opening obligations : Int)
    (fits_cut : obligations ≤ fixed + opening) :
    obligations - fixed ≤ opening := by omega

-- Same-quarter clearing does not create cash; end balances also include dues.
theorem net_settlement_conserves (cashA cashB receiptA receiptB sentA sentB dueA dueB : Int) :
    (cashA + receiptA - sentA + sentB - dueA) +
      (cashB + receiptB - sentB + sentA - dueB) =
    cashA + cashB + receiptA + receiptB - dueA - dueB := by omega

end CappedFiscalClearing
