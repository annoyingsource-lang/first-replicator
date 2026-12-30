import GardenOfEden.AllShapes

/-!
# Checks that the definitions mean what they should, and two corollaries
-/

namespace GardenOfEden

/-- The six tables, written out. -/
theorem isSix_iff (k : ℕ) (g : Bool → ℕ → Bool) :
    IsSix k g ↔
      (∀ c, ∀ s ≤ k, g c s = c) ∨ (∀ c, ∀ s ≤ k, g c s = !c) ∨
      (∀ c, ∀ s ≤ k, g c s = decide (s % 2 = 1)) ∨ (∀ c, ∀ s ≤ k, g c s = decide (s % 2 = 0)) ∨
      (∀ c, ∀ s ≤ k, g c s = xor c (decide (s % 2 = 1))) ∨
      (∀ c, ∀ s ≤ k, g c s = xor c (decide (s % 2 = 0))) := by
  simp [IsSix, sixRules]

/-- Conway's Game of Life: birth on 3 neighbours, survival on 2 or 3. -/
def life : Bool → ℕ → Bool := fun c s => decide (s = 3) || (c && decide (s = 2))

def blinkerH : Config := fun p => decide (p.1 = 0 ∧ -1 ≤ p.2 ∧ p.2 ≤ 1)
def blinkerV : Config := fun p => decide (p.2 = 0 ∧ -1 ≤ p.1 ∧ p.1 ≤ 1)

/-- `step` with the Life table turns a horizontal blinker into a vertical one
(checked on the 7x7 block around it). -/
example : ((List.range 7).all fun i => (List.range 7).all fun j =>
    step (otRule mooreNbhd life) blinkerH ((i : ℤ) - 3, (j : ℤ) - 3)
      == blinkerV ((i : ℤ) - 3, (j : ℤ) - 3)) = true := by decide +kernel

/-- The Game of Life has a Garden of Eden (Moore 1962; here as a corollary). -/
theorem life_not_surjective : ¬ Function.Surjective (step (otRule mooreNbhd life)) := by
  rw [lifeLike_surjective_iff]
  unfold IsSix
  decide

/-- Rule 30 as an outer-totalistic rule: the cell itself is the left end, its
two neighbours are the next two cells of the row; new state = c xor (s ≥ 1). -/
def rule30 : Bool → ℕ → Bool := fun c s => xor c (decide (1 ≤ s))

/-- A rule that is surjective without being one of the six: the neighbours
are the two cells to the right, the centre is a corner. -/
theorem rule30_surjective :
    Function.Surjective (step (otRule [(1, 2), (2, 2)] rule30)) := by
  refine (all_shapes [(1, 2), (2, 2)] (by decide) (by decide) rule30).2 (Or.inr ⟨?_, ?_⟩)
  · exact ⟨(-1, -1), by decide⟩
  · intro s _
    simp [rule30]

end GardenOfEden

#print axioms GardenOfEden.life_not_surjective
#print axioms GardenOfEden.rule30_surjective
