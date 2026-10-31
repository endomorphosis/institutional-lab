import ViableInvasion
open ViableInvasion
example : replacementGap 4 5 8 10 = 0 := by decide
example : replacementGap 5 5 8 10 = 5 := by decide
example : replacementGap 3 5 8 10 = -5 := by decide
example : weightedNextNumerator 5 5 8 10 20 10 - 10*weightedPopulation 5 10 20 10 = 50 := by decide
example : weightedNextNumerator 3 5 8 10 20 10 - 10*weightedPopulation 5 10 20 10 = -50 := by decide
example : populationEnd 100 5 10 0 0 = 95 := by decide
example : populationEnd 100 5 10 8 0 = 103 := by decide
example : foodEnd 0 10 (foodNeed 6 2 2 2 0 0) = -2 := by decide
example : physical (tagControl ⟨2,10,20,0⟩ 99) = physical ⟨2,10,20,0⟩ := by decide
example : physical (install ⟨2,10,20,0⟩ 0 99) ≠ physical (tagControl ⟨2,10,20,0⟩ 99) := by decide
example : ReproductiveEcology.PairESS residentPureA ∧ ReproductiveEcology.PairESS residentPureB := by decide
example : (2*(1+1) : Int) < 0+4+4+0 := by decide
example : residentAgainstEqualMixtureNumerator = 4 ∧ equalMixtureSelfNumerator = 8 := by decide
example : counterexamplePayoff .mutantA .resident = counterexamplePayoff .resident .resident := by decide
example : (4*12 : Int) ≥ 3*16 ∧ (12 : Int) < 16 := by decide
