import EndpointCoverageBridge
open EndpointCoverageBridge

-- A bridge can reduce the error, and either direction can attain equality.
example : l1 ([(4, -3), (-5, 2)].map (fun (x : Int × Int) => x.1 + x.2)) = 4 := by decide
example : l1 [4, -5] = l1 [1, -3] + l1 [-3, 2] := by decide
example : l1 [7, -7] = l1 [4, -5] + l1 [3, -2] := by decide
