/-
Why this theorem cannot be proven (Logical Fallacy & Type Mismatch):

Consider a real-world example:
- P = "It is raining"
- Q = "The road is wet"

1. Logical error (Affirming the consequent):
   - h1 : P → Q means "If it is raining, then the road is wet." (One-way implication).
   - h2 : Q means "The road is wet."
   - Goal (: P) asks us to prove "It is raining."
   This is invalid because the road could be wet for other reasons (e.g., a garden hose).

2. Technical error in Lean (`exact h1 h2`):
   - `h1` is a function expecting an input of type `P` to produce `Q`.
   - `h2` has type `Q`, not `P`.
   - Passing `h2` into `h1` causes a type mismatch, and even if it worked, it would yield `Q` instead of the required goal `P`.
-/

-- Example of an invalid proof (commented out so the file compiles without errors):
-- theorem false_claim (P Q : Prop) (h1 : P → Q) (h2 : Q) : P := by
--   exact h1 h2
