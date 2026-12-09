/-
Why this theorem IS valid (Modus Ponens):

Using the same real-world example:
- P = "It is raining"
- Q = "The road is wet"

1. Logical validity:
   - h1 : P → Q means "If it is raining, then the road is wet."
   - h2 : P means "It is raining."
   - Goal (: Q) asks us to prove "The road is wet."
   Since it is raining and rain makes the road wet, Q must be true.

2. Technical execution in Lean (`exact h1 h2`):
   - `h1` is a function expecting an input of type `P` to produce `Q`.
   - `h2` has type `P`, which matches the expected input of `h1`.
   - Applying `h1` to `h2` (`h1 h2`) produces a proof of type `Q`, matching our goal (`No goals`).
-/

/-- Valid proof of Modus Ponens: If P implies Q, and P is true, then Q is true. -/
theorem modus_ponens (P Q : Prop) (h1 : P → Q) (h2 : P) : Q := by
  exact h1 h2
