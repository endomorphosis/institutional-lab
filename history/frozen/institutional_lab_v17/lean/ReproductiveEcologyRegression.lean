import ReproductiveEcology
open ReproductiveEcology

-- Symmetric 2x2 matrices use row-player payoffs; Contest order is rr,mr,rm,mm.
-- Coordination [[4,0],[0,3]]: either resident resists a rare pure alternative.
example : PairESS ⟨4,0,0,3⟩ ∧ PairESS ⟨3,0,0,4⟩ := by decide
-- Anti-coordination [[1,4],[3,2]]: both rare pure alternatives invade.
example : ¬ PairESS ⟨1,3,4,2⟩ ∧ ¬ PairESS ⟨2,4,3,1⟩ := by decide
-- Dominance [[4,3],[2,1]].
example : PairESS ⟨4,2,3,1⟩ ∧ ¬ PairESS ⟨1,3,2,4⟩ := by decide
-- All ties are neutral, not strict evolutionary stability.
example : ¬ PairESS ⟨2,2,2,2⟩ := by decide
-- First-order tie needs the second ESS condition.
example : PairESS ⟨2,2,3,1⟩ ∧ ¬ PairESS ⟨2,2,1,3⟩ := by decide
example : mixtureGap ⟨2,2,3,1⟩ 1000 1 = 2 := by decide
-- Rare resistance does not imply stability at a large invasion fraction.
example : PairESS ⟨4,3,0,10⟩ ∧
    mixtureGap ⟨4,3,0,10⟩ 100 1 = 89 ∧
    mixtureGap ⟨4,3,0,10⟩ 100 20 = -120 := by decide
-- Assortment threshold flips without changing the actors' labels.
example : assortmentAdvantage 8 5 3 10 = 10 ∧
    assortmentAdvantage 2 5 3 10 = -20 := by decide
example : assortmentAdvantage 0 10 1 10 = -10 := by decide
-- High fertility is favorable only with sufficient survival.
example : matureNumerator 8 2 = 16 ∧ matureNumerator 3 8 = 24 := by decide
example : matureNumerator 8 8 = 64 ∧ matureNumerator 3 8 = 24 := by decide
-- An extra pair bond can win, tie, or lose as real costs change.
example : extraBondGain 9 2 1 1 = 5 := by decide
example : extraBondGain 4 2 1 1 = 0 := by decide
example : extraBondGain 3 2 1 1 = -1 := by decide
-- A more valuable prospective partner can be worse when acceptance is rare.
example : mateChoiceNumerator 2 10 < mateChoiceNumerator 8 4 := by decide
-- Regeneration alone does not guarantee sustainable harvest.
example : renewableNext 20 5 4 1 = 20 := by decide
example : renewableNext 20 5 6 1 = 18 := by decide
example : renewableNext 20 5 24 1 = 0 := by decide
-- Exhaustible extraction cannot continue beyond initial stock.
example : finiteNext 12 4 = 8 ∧ finiteNext (finiteNext (finiteNext 12 4) 4) 4 = 0 := by decide
-- Missing replacement cannot become evidence of viable stability.
example : ¬ ViableResident 0 1 ∧ ViableResident 3 3 := by decide

-- Anti-coordination has a 1/2 interior composition even without a pure ESS.
example : interiorScale ⟨1,3,4,2⟩ = 4 ∧
    interiorMutants ⟨1,3,4,2⟩ = 2 ∧
    mixtureGap ⟨1,3,4,2⟩ 4 2 = 0 := by decide
