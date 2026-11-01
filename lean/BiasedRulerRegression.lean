import BiasedRuler
open BiasedRuler

-- V23 hypothetical enterprise-value interval [1360,1390], gain 1000.
-- Owner, denominator 1: total extra private utility threshold [360,390].
example : deterrent owner 1000 1360 0 = 360 ∧
    deterrent owner 1000 1390 0 = 390 := by decide
example : deviation owner 1000 1360 359 0 < 0 ∧
    deviation owner 1000 1360 360 0 = 0 ∧
    0 < deviation owner 1000 1360 361 0 := by decide
-- 1/10 exposure: denominator-scaled utility threshold [360,390],
-- i.e. unscaled utility [36,39]. No rounding or inferred preference measurement.
example : deviation tenthShare 1000 1360 (10 * 36) 0 = 0 ∧
    deviation tenthShare 1000 1390 (10 * 39) 0 = 0 := by decide
example : 0 < deviation tenthShare 1000 1360 (10 * 37) 0 ∧
    deviation tenthShare 1000 1390 (10 * 37) 0 < 0 := by decide
-- Sanction is denominator-scaled too; using 1 instead of 10 here is wrong.
example : deviation tenthShare 1000 1360 (10 * 37) (10 * 1) = 0 := by decide
-- Bonus and sanction can be netted only once, with disjoint components.
example : deviation owner 1000 1360 (100 + 200 + 80) 20 = 0 := by decide
-- Fully unexposed manager can be deterred by credible sanctions, not exit alone.
example : deviation executive 2 100000 3 4 < 0 ∧
    0 < deviation executive 2 100000 3 2 := by decide
-- Signed loss: retaining the resident costs 4 relative to their departure.
example : 0 < deviation owner 0 (-4) 0 0 := by decide
-- Unbounded preferences, not all actual people: constructive countertype.
example : ∀ penalty : Int, penalty ≤ 1000000 → 0 < 1000001 - penalty := by
  intro penalty hp; omega
-- Weak restraint at cap, strict harmful preference immediately above cap.
example : (∀ b : Int, b ≤ 360 → deviation owner 1000 1360 b 0 ≤ 0) :=
  (robust_restraint_iff owner 1000 1360 0 360).mpr (by decide)
-- Fixed finite parameters: each departure loses 2 enterprise value but yields
-- 3 private utility to the owner; baseline temptation is 1. No mass deters.
example : ∀ mass : Nat, 0 < exitFeedback owner 1 0 0 2 3 mass :=
  no_exit_mass_can_deter owner 1 0 0 2 3 (by decide) (by decide)
example : exitFeedback owner 1 0 0 2 3 0 = 1 ∧
    exitFeedback owner 1 0 0 2 3 100 = 101 := by decide
-- Even zero slope defeats exit discipline when baseline temptation is positive.
example : ∀ mass : Nat, 0 < exitFeedback owner 1 0 0 2 2 mass :=
  no_exit_mass_can_deter owner 1 0 0 2 2 (by decide) (by decide)
-- Favorable feedback remains possible under the very same representation.
example : exitFeedback owner 1 0 0 2 0 1 < 0 := by decide
