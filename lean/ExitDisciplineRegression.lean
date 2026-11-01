import ExitDiscipline
open ExitDiscipline

-- Strict preference is required; an indifferent resident does not exit by convention.
example : feasible {mobile with destination := 4} = false := by decide
example : feasible {mobile with admitted := false} = false := by decide
example : feasible {mobile with departureAllowed := false} = false := by decide
-- Feasible exit with zero net exposure provides no private discipline.
example : count feasible [{mobile with lostContribution := 0}] = 1 ∧
    (100 : Int) < extractReturn 100 1 [{mobile with lostContribution := 0}] := by decide
-- Same resident attributes; cost increase can destroy affordability and response.
example : loss (fun r => feasible {r with movingCost := 4}) [mobile] = 0 ∧
    loss feasible [mobile] = 4 := by decide
-- A hypothetical lower bound, not a calibrated estimate.
example : extractReturn 100 6 [mobile, mobile] ≤ 100 :=
  scenarioMassBoundSufficient 100 6 3 2 [mobile, mobile] (by decide)
    (by intro r hr he; simp at hr; subst r; decide)
    (by decide)

/- Shared numerical witnesses with the separately implemented scenario assay.
These are HYPOTHESIZED finite-person count bounds, not realized population counts,
not bounds identified from SHED alone, and not a refinement of Fraction expected
mass. All contribution assumptions are stipulated. The last example doubles
owner-value units to represent a contribution of one half without rounding. -/
example (rs : List Resident)
    (mass : 680 ≤ count feasible rs)
    (value : ∀ r ∈ rs, feasible r = true → 2 ≤ r.lostContribution) :
    extractReturn 0 1000 rs < 0 :=
  scenarioLowerBoundStrictRestraint 0 1000 2 680 rs mass value (by decide)

example (rs : List Resident)
    (mass : count feasible rs ≤ 100)
    (value : ∀ r ∈ rs, feasible r = true → r.lostContribution ≤ 2) :
    (0 : Int) < extractReturn 0 1000 rs :=
  scenarioUpperBoundStrictExtraction 0 1000 2 100 rs mass value (by decide)

example (rs : List Resident)
    (mass : count feasible rs ≤ 0)
    (value : ∀ r ∈ rs, feasible r = true → r.lostContribution ≤ 2) :
    (0 : Int) < extractReturn 0 1000 rs :=
  scenarioUpperBoundStrictExtraction 0 1000 2 0 rs mass value (by decide)

example (rs : List Resident)
    (mass : count feasible rs ≤ 695)
    (value : ∀ r ∈ rs, feasible r = true → r.lostContribution ≤ 1) :
    (0 : Int) < extractReturn 0 2000 rs :=
  scenarioUpperBoundStrictExtraction 0 2000 1 695 rs mass value (by decide)
