import FiscalChannelExitDesign

open FiscalChannelExitDesign

-- A positive rail response restricted to split-authority and open exit.
example : contrast (fun j s e => if !j && s && e then 1 else 0) = 1 := by decide

-- The same rail response under both signature arrangements cancels.
example : contrast (fun _ s e => if s && e then 1 else 0) = 0 := by decide
