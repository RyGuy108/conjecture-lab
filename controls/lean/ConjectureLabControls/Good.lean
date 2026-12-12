import ConjectureLabControls.Challenge

/-! Positive control: a kernel-checked proof of the frozen claim. The audit must accept it. -/

namespace ConjectureLabControls.Good

open ConjectureLabControls.Challenge

theorem claim : Claim := by
  show 2 + 2 = 4
  decide

end ConjectureLabControls.Good
