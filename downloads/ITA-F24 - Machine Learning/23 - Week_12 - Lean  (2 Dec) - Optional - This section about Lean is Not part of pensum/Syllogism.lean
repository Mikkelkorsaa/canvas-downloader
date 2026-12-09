/-
Hypothetical Syllogism (Transitivity of Implication):

Using a real-world example:
- P = "It is raining"
- Q = "The road is wet"
- R = "The road is slippery"

1. Logical validity:
   - h1 : P → Q means "If it is raining, then the road is wet."
   - h2 : Q → R means "If the road is wet, then the road is slippery."
   - h3 : P means "It is raining."
   - Goal (: R) asks us to prove "The road is slippery."
   By chaining the two implications together (P → Q → R), P leads directly to R.

2. Technical execution in Lean:
   - First, applying `h1` to `h3` (`h1 h3`) gives us a proof of `Q`.
   - Next, applying `h2` to that result (`h2 (h1 h3)`) gives us a proof of `R`.
-/

/-- Valid proof of Syllogism in one line using function composition. -/
theorem syllogisme (P Q R : Prop) (h1 : P → Q) (h2 : Q → R) (h3 : P) : R := by
  exact h2 (h1 h3)

/-- Alternative step-by-step proof using the `have` tactic to store the intermediate step `Q`. -/
theorem syllogisme_trin_for_trin (P Q R : Prop) (h1 : P → Q) (h2 : Q → R) (h3 : P) : R := by
  have hQ : Q := h1 h3
  exact h2 hQ

