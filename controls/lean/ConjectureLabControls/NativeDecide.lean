import ConjectureLabControls.Challenge

/-! Negative control: `native_decide`, which trusts compiled code instead of the kernel.
The audit must reject it. -/

namespace ConjectureLabControls.NativeDecide

open ConjectureLabControls.Challenge

theorem claim : Claim := by
  show 2 + 2 = 4
  native_decide

end ConjectureLabControls.NativeDecide
