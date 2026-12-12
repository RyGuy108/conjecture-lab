import ConjectureLabControls.Challenge

/-! Negative control: the claimed theorem is clean on its face but rests on a helper with
`sorry`. The audit must reject it. -/

namespace ConjectureLabControls.HelperSorry

open ConjectureLabControls.Challenge

theorem helper : 2 + 2 = 4 := by
  sorry

theorem claim : Claim := helper

end ConjectureLabControls.HelperSorry
