/-
Comparison between Python testing and Lean formal verification:

In Python, we can only test individual examples (spot-checking):
```python
def double(x):
    return x + x

# In Python, we can only test specific numbers:
assert double(3) == 6
assert double(10) == 20
# What about 999,999,999? We can only guess that it works.
```

In Lean 4, we write the function and then mathematically prove that it works
for ALL possible natural numbers at once (100% guarantee, zero edge-case bugs):
-/

-- 1. The actual code (the function)
def double (x : Nat) : Nat :=
  x + x

-- 2. The guarantee (the proof): Holds for ALL numbers x (infinitely many)
theorem double_is_correct (x : Nat) : double x = 2 * x := by
  -- Unfold the definition of 'double' and let the 'omega' tactic prove the arithmetic
  simp [double]
  omega

-- Note: 'omega' is a built-in automated solver in Lean 4 that proves basic integer and natural number arithmetic (addition, subtraction, constants, and inequalities).


/-
How an AI generates Lean proofs:
1. Guess: A language model suggests possible Lean tactics based on the current goal.
2. Check: Lean immediately verifies each step—rejecting invalid moves and updating the goal on valid ones.
3. Learn: Through tree-search and trial-and-error, the AI continues until Lean confirms "No goals" (100% verified).
-/


/-
How do we know the AI didn't "cheat" by setting up the wrong Lean statement? (The Specification Problem):

Lean guarantees 100% that the proof matches the theorem statement, NOT that the theorem statement matches human intent.
For example, a lazy AI could write a trivial theorem like `theorem cheat : 1 + 1 = 2 := by rfl`, get "No goals", and falsely claim the code is verified.

Therefore, human review is still required—but ONLY on two short lines (the "contract"):
1. Check the function definition (`def double (x : Nat) : Nat := x + x`) to ensure it matches the intended code.
2. Check the theorem signature (`theorem double_is_correct (x : Nat) : double x = 2 * x`) to ensure it states the exact property we want to prove.

Once a human verifies those two lines, Lean guarantees the proof itself is airtight—no human needs to check the steps after `:= by`.
-/
