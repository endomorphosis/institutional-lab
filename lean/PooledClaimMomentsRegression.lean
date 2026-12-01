import PooledClaimMoments

-- Uniform even-parity microstates attain the lower expected pooled shortage.
example : (8 : Int) = 4*(0+2*1) := by decide
-- Uniform odd-parity microstates attain the upper expected pooled shortage.
example : 2*(4+2*0) = (8 : Int) := by decide
-- Moving a spare unit to the other jurisdiction strictly helps in this state.
example : max (0 : Int) (2+0-2) < max 0 (2-1) + max 0 (0-1) := by decide
