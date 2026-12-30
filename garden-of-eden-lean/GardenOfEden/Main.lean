import GardenOfEden.Totalistic
import GardenOfEden.Certificates

/-!
# Which outer-totalistic rules have no Garden of Eden

For the von Neumann (4 neighbours), hexagonal (6) and Moore (8, "Life-like")
neighbourhoods: a two-state outer-totalistic rule is surjective if and only
if it is one of six rules.
-/

namespace GardenOfEden

/-- Window positions are (row, column); the centre is `(1, 1)`. -/
def vonNeumannNbhd : List (Fin 3 × Fin 3) := [(0, 1), (1, 0), (1, 2), (2, 1)]
def hexagonalNbhd : List (Fin 3 × Fin 3) := [(0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1)]
def mooreNbhd : List (Fin 3 × Fin 3) :=
  [(0, 0), (0, 1), (0, 2), (1, 0), (1, 2), (2, 0), (2, 1), (2, 2)]

theorem vonNeumann_data : dataOK vonNeumannNbhd 4 vonNeumannData = true := by decide +kernel
theorem vonNeumann_tree : treeOK 4 false vonNeumannData vonNeumannOrder 0 0 = true := by decide +kernel

theorem vonNeumann_surjective_iff (g : Bool → ℕ → Bool) :
    Function.Surjective (step (otRule vonNeumannNbhd g)) ↔ IsSix 4 g :=
  ⟨fun hs => (classify vonNeumannNbhd 4 (by decide) false vonNeumannData vonNeumann_data
    (treeOK_all 4 false _ _ vonNeumann_tree) g hs).resolve_right (by simp),
   six_surjective vonNeumannNbhd (by decide) (by decide) (by decide) 4 (by decide) g⟩

theorem hexagonal_data : dataOK hexagonalNbhd 6 hexagonalData = true := by decide +kernel
theorem hexagonal_tree : treeOK 6 false hexagonalData hexagonalOrder 0 0 = true := by decide +kernel

theorem hexagonal_surjective_iff (g : Bool → ℕ → Bool) :
    Function.Surjective (step (otRule hexagonalNbhd g)) ↔ IsSix 6 g :=
  ⟨fun hs => (classify hexagonalNbhd 6 (by decide) false hexagonalData hexagonal_data
    (treeOK_all 6 false _ _ hexagonal_tree) g hs).resolve_right (by simp),
   six_surjective hexagonalNbhd (by decide) (by decide) (by decide) 6 (by decide) g⟩

theorem moore_data : dataOK mooreNbhd 8 mooreData = true := by decide +kernel

theorem moore_tree : treeOK 8 false mooreData mooreOrder 0 0 = true := by decide +kernel

/-- **Life-like rules.** An outer-totalistic two-state rule on the Moore
neighbourhood is surjective (has no Garden of Eden) if and only if its table
is one of the six in `sixRules`. -/
theorem lifeLike_surjective_iff (g : Bool → ℕ → Bool) :
    Function.Surjective (step (otRule mooreNbhd g)) ↔ IsSix 8 g :=
  ⟨fun hs => (classify mooreNbhd 8 (by decide) false mooreData moore_data (treeOK_all 8 false _ _ moore_tree) g hs).resolve_right (by simp),
   six_surjective mooreNbhd (by decide) (by decide) (by decide) 8 (by decide) g⟩

end GardenOfEden

#print axioms GardenOfEden.lifeLike_surjective_iff
#print axioms GardenOfEden.vonNeumann_surjective_iff
#print axioms GardenOfEden.hexagonal_surjective_iff

