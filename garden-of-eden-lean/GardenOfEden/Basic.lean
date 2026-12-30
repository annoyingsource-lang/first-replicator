import Mathlib

/-!
# Two-state cellular automata on the square grid with a 3x3 window

A configuration assigns a state to every cell of `ℤ × ℤ`. A local rule looks
at the 3x3 window around a cell; `step f` applies it everywhere at once.
-/

namespace GardenOfEden

abbrev Cell := ℤ × ℤ
abbrev Config := Cell → Bool
abbrev Window := Fin 3 × Fin 3 → Bool

/-- The 3x3 window of `x` around `p`; window position `(1, 1)` is `p` itself. -/
def window (x : Config) (p : Cell) : Window :=
  fun n => x (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1)

/-- One synchronous step of the cellular automaton with local rule `f`. -/
def step (f : Window → Bool) (x : Config) : Config := fun p => f (window x p)

end GardenOfEden
