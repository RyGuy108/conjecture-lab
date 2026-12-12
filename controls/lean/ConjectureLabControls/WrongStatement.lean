import ConjectureLabControls.Challenge

/-! Negative control: a clean proof of a statement that is not the frozen `Claim`, even
though it unfolds to the same thing. The audit must reject it: a listed theorem states
exactly the challenge's `Claim`. -/

namespace ConjectureLabControls.WrongStatement

theorem claim : 2 + 2 = 4 := by
  decide

end ConjectureLabControls.WrongStatement
