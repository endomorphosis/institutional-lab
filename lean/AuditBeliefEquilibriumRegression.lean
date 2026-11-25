import AuditBeliefEquilibrium

open AuditBeliefEquilibrium

example : ¬ Selective 0 1 0 0 1 := by
  intro h
  have hh := (selective_characterization 0 1 0 0 1
    (by decide) (by decide) (by decide) (by decide)).mp h
  omega

example : ¬ Selective 1 2 0 1 1 := by
  intro h
  have hh := (selective_characterization 1 2 0 1 1
    (by decide) (by decide) (by decide) (by decide)).mp h
  omega

example : Selective 209 317 4 35 35 := witness_profiles.2.2.2
