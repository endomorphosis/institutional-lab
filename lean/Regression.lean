import InstitutionalFalsification
open InstitutionalFalsification
-- These kernel-checked examples ensure the distinguishing comparisons remain strict.
example : Portfolio.utility Portfolio.alice .q ≠ Portfolio.utility Portfolio.alice .p := by decide
example : Portfolio.utility Portfolio.bob .q ≠ Portfolio.utility Portfolio.bob .p := by decide
example : ¬ Exit.Nash .low .stay := by
  intro h
  have hh := h.1 .high
  have hn : ¬ Exit.owner .high .stay ≤ Exit.owner .low .stay := by decide
  exact hn hh
example : ¬ Exit.Nash .high .leave := by
  intro h
  have hh := h.2 .stay
  have hn : ¬ Exit.resident .high .stay ≤ Exit.resident .high .leave := by decide
  exact hn hh
example : Commitment.repudiate 100 13 5 8 = Commitment.honor 100 := by decide
example : Invasion.examplePayoff .mutant .resident > Invasion.examplePayoff .resident .resident := by decide
