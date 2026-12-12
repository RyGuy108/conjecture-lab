import ConjectureLabControls.Challenge

/-! Negative control: a custom axiom. The audit must reject it. -/

namespace ConjectureLabControls.CustomAxiom

open ConjectureLabControls.Challenge

axiom cheat : 2 + 2 = 4

theorem claim : Claim := cheat

end ConjectureLabControls.CustomAxiom
