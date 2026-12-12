import ConjectureLabControls.Challenge

/-! Negative control: `sorry`. The audit must reject it (sorryAx). -/

namespace ConjectureLabControls.UsesSorry

open ConjectureLabControls.Challenge

theorem claim : Claim := by
  sorry

end ConjectureLabControls.UsesSorry
