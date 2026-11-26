import HennepinRateBridge

-- Compare the two modeled rates by clearing the positive local bases.
-- Target in cents, the two published lagged rates in 1/100000 units.
def rateDeltaNum (b0 d0 cents0 prior0 b1 d1 cents1 prior1 : Int) : Int :=
  b0 * (1000*cents1 - d1*prior1) - b1 * (1000*cents0 - d0*prior0)

-- Same final capacity inputs but the prior vintage's certified levy.
example : rateDeltaNum 676567024 85791662 49737846500 57655 676965569 87318359 49737846500 66206 < 0 := by decide
example : rateDeltaNum 186746035 14625713 8787621100 39820 185538909 14939670 8787621100 43939 < 0 := by decide
example : rateDeltaNum 33061195 11035214 2637174058 56766 32993262 11128316 2637174058 60820 < 0 := by decide
example : rateDeltaNum 189264030 5370822 5875085400 28412 192305068 5155942 5875085400 30236 < 0 := by decide

-- Substituting the observed final certified levies reverses all four signs.
example : 0 < rateDeltaNum 676567024 85791662 49737846500 57655 676965569 87318359 53791273300 66206 := by decide
example : 0 < rateDeltaNum 186746035 14625713 8787621100 39820 185538909 14939670 9399546859 43939 := by decide
example : 0 < rateDeltaNum 33061195 11035214 2637174058 56766 32993262 11128316 2763337200 60820 := by decide
example : 0 < rateDeltaNum 189264030 5370822 5875085400 28412 192305068 5155942 6342767300 30236 := by decide
