import IntegratedLedger
open IntegratedLedger

-- Positive exact contracts.
example : (10 - 3 : Int) + (4 + 3) = 10 + 4 := transferConserves 10 4 3
example : (10 - 3 : Nat) + (4 + 3) = 10 + 4 := feasibleTransfer 10 4 3 (by decide)
example : (10 - 3 : Int) + 4 = 10 + 4 - 3 := consumeOnce 10 4 3
example : (50 - 8 - 5 : Int) + (7 + 8 - 2 + 5 - 1) + (3 + 2 + 1) = 50 + 7 + 3 :=
  harvestTaxConserves 50 7 3 8 5 2 1
example : availableCash 12 7 = 5 := by decide
example : availableCash 4 7 = 0 := by decide
example : (7 : Int) ≤ 12 - 5 := fundedReserveRetained 12 7 5 (by decide) (by decide)
example : (0 : Int) ≤ 4 - 0 := payoutNonnegativeBalance 4 7 0 (by decide) (by decide) (by decide)
example : (10 - 6 : Nat) + (2 + 6) = 10 + 2 := escrowAllocation 10 2 6 (by decide)
example : (4 : Nat) + (8 - 6) + (1 + 6) = 4 + 8 + 1 := escrowRelease 4 8 1 6 (by decide)
example : (10 - 6 : Int) + ((2 + 6) - 6) + (1 + 6) = 10 + 2 + 1 := escrowRoundTrip 10 2 1 6
example : (13 : Int) = 10 + (5 + 2) - (1 + 3) :=
  composePhases 10 14 13 5 2 1 3 (by decide) (by decide)
example : applyRemoval (some 9) 9 = none := targetedRemoval 9
example : applyRemoval (some 10) 9 = some 10 := successorProtected 9 10 (by decide)
example : applyRemoval none 9 = none := vacantOfficeUnchanged 9
example : (10 + 2 - 3 : Nat) + 3 = 10 + 2 := populationBookkeeping 10 2 3 (by decide)
-- Runtime-aligned one-copy-per-person binary locus bookkeeping.
example : (5 : Int) + 4 = 1 * 9 :=
  alleleCopyBookkeeping 1 10 2 3 9 6 4 1 1 2 1 5 4
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
-- Separate two-copy mathematical illustration; not the runtime model.
example : (9 : Int) + 9 = 2 * 9 :=
  alleleCopyBookkeeping 2 10 2 3 9 12 8 1 3 4 2 9 9
    (by decide) (by decide) (by decide) (by decide) (by decide) (by decide)
example : (12 - 2 + 1 : Int) + (8 + 2 - 1) = 12 + 8 := mutationConservesCopies 12 8 2 1

-- Counterexamples block tempting but false strengthening of these contracts.
-- Unfunded Nat subtraction cannot certify a conserved transfer.
example : (2 - 5 : Nat) + (1 + 5) ≠ 2 + 1 := by decide
-- Distribution based on profit rather than cash can spend below reserve.
example : (100 : Int) > availableCash 12 7 ∧ 12 - 100 < 7 := by decide
-- Adding claim face value as inventory double counts the reservation.
example : (10 - 6 : Int) + (2 + 6) + 6 ≠ 10 + 2 := by decide
-- Debiting free cash again on release is also a conservation error.
example : ((10 - 6) - 6 : Int) + ((2 + 6) - 6) + (1 + 6) ≠ 10 + 2 + 1 := by decide
-- An office-only command that blindly clears the office loses the successor.
example : applyRemoval (some 10) 9 ≠ none := by decide
-- Reusing the same ID defeats actor-bound successor protection.
example : applyRemoval (some 9) 9 ≠ some 9 := by decide
-- Impossible deaths cannot be hidden by truncated subtraction.
example : (2 + 1 - 5 : Nat) + 5 ≠ 2 + 1 := by decide
-- Runtime one-copy births cannot add two copies.
example : (6 + 2 : Int) + 4 ≠ 1 * (10 + 1) := by decide
-- In the separate two-copy illustration, a one-copy birth violates its ledger.
example : (12 + 1 : Int) + 8 ≠ 2 * (10 + 1) := by decide
