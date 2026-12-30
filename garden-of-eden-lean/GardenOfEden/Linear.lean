import GardenOfEden.Basic

/-!
# Parity rules are surjective

A rule that takes the sum modulo 2 of a non-empty set of window cells
(optionally complemented) is surjective. The proof builds a predecessor
explicitly: order the cells by the level `3 * row + column`; in every window
one cell of the set is strictly highest and one strictly lowest, so a
predecessor can be filled in level by level, upwards from a band of dead
cells and downwards from it.
-/

namespace GardenOfEden

/-- Sum modulo 2 of the window cells listed in `N`. -/
def par (N : List (Fin 3 × Fin 3)) (w : Window) : Bool :=
  N.foldr (fun n acc => xor (w n) acc) false

@[simp] theorem par_nil (w : Window) : par [] w = false := rfl
@[simp] theorem par_cons (a : Fin 3 × Fin 3) (l : List (Fin 3 × Fin 3)) (w : Window) :
    par (a :: l) w = xor (w a) (par l w) := rfl

theorem par_congr {N : List (Fin 3 × Fin 3)} {w w' : Window} (h : ∀ n ∈ N, w n = w' n) :
    par N w = par N w' := by
  induction N with
  | nil => rfl
  | cons a l ih =>
    simp only [par_cons]
    rw [h a (by simp), ih (fun n hn => h n (by simp [hn]))]

theorem par_update {N : List (Fin 3 × Fin 3)} (hN : N.Nodup) {n0 : Fin 3 × Fin 3} (hn0 : n0 ∈ N)
    (w : Window) (v : Bool) :
    par N (Function.update w n0 v) = xor (xor v (w n0)) (par N w) := by
  induction N with
  | nil => simp at hn0
  | cons a l ih =>
    rw [List.nodup_cons] at hN
    simp only [par_cons]
    by_cases ha : a = n0
    · subst ha
      have e : par l (Function.update w a v) = par l w :=
        par_congr (fun n hn => by
          rw [Function.update_of_ne]; rintro rfl; exact hN.1 hn)
      rw [e, Function.update_self]
      generalize w a = u
      generalize par l w = r
      cases v <;> cases u <;> cases r <;> rfl
    · have hn0' : n0 ∈ l := by
        rcases List.mem_cons.1 hn0 with h | h
        · exact absurd h.symm ha
        · exact h
      rw [ih hN.2 hn0', Function.update_of_ne ha]
      generalize w a = u
      generalize w n0 = u'
      generalize par l w = r
      cases v <;> cases u <;> cases u' <;> cases r <;> rfl

theorem par_eq_count (N : List (Fin 3 × Fin 3)) (w : Window) :
    par N w = decide (N.countP (fun n => w n) % 2 = 1) := by
  induction N with
  | nil => simp
  | cons a l ih =>
    rw [par_cons, ih, List.countP_cons]
    rcases Nat.mod_two_eq_zero_or_one (l.countP fun n => w n) with h | h <;>
      cases hw : w a <;> simp [h, Nat.add_mod]

/-- The parity rule on the cells `N`, complemented if `b`. -/
def linRule (N : List (Fin 3 × Fin 3)) (b : Bool) : Window → Bool := fun w => xor b (par N w)

/-- `f` only looks at the window cells in `N`, and its value flips whenever
the cell `n0` flips. -/
structure Permutive (f : Window → Bool) (N : List (Fin 3 × Fin 3)) (n0 : Fin 3 × Fin 3) :
    Prop where
  congr : ∀ w w' : Window, (∀ n ∈ N, w n = w' n) → f w = f w'
  update : ∀ (w : Window) (v : Bool), f (Function.update w n0 v) = xor (xor v (w n0)) (f w)

theorem linRule_permutive (N : List (Fin 3 × Fin 3)) (hN : N.Nodup) (b : Bool)
    (n0 : Fin 3 × Fin 3) (hn0 : n0 ∈ N) : Permutive (linRule N b) N n0 := by
  constructor
  · intro w w' h
    unfold linRule
    rw [par_congr h]
  · intro w v
    unfold linRule
    rw [par_update hN hn0]
    generalize w n0 = u
    generalize par N w = r
    cases b <;> cases v <;> cases u <;> cases r <;> rfl

/-- The solution of one half of the problem, by recursion on the height `h`:
dead where `h < 0`; elsewhere the value that makes the window in which this
cell sits at position `n0` come out right. -/
noncomputable def sol (f : Window → Bool) (n0 : Fin 3 × Fin 3) (h : Cell → ℤ)
    (y : Config) (q : Cell) : Bool :=
  if hq : h q < 0 then false
  else
    xor (y (q.1 - (n0.1.val : ℤ) + 1, q.2 - (n0.2.val : ℤ) + 1))
      (f (fun n =>
        if hlt : h (q.1 - (n0.1.val : ℤ) + 1 + (n.1.val : ℤ) - 1,
                    q.2 - (n0.2.val : ℤ) + 1 + (n.2.val : ℤ) - 1) < h q then
          sol f n0 h y (q.1 - (n0.1.val : ℤ) + 1 + (n.1.val : ℤ) - 1,
                          q.2 - (n0.2.val : ℤ) + 1 + (n.2.val : ℤ) - 1)
        else false))
termination_by (h q + 1).toNat
decreasing_by omega

/-- If in every window the cell at position `n0` is strictly the highest of
the cells that `f` looks at, and `f` flips with it, then every target can be
met at all windows whose `n0` cell has height at least 0, by a configuration
that is dead below height 0. -/
theorem half (f : Window → Bool) (N : List (Fin 3 × Fin 3)) (n0 : Fin 3 × Fin 3)
    (hf : Permutive f N n0) (h : Cell → ℤ)
    (hh : ∀ p : Cell, ∀ n ∈ N, n ≠ n0 →
      h (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1)
        < h (p.1 + (n0.1.val : ℤ) - 1, p.2 + (n0.2.val : ℤ) - 1))
    (y : Config) :
    ∃ x : Config, (∀ q, h q < 0 → x q = false) ∧
      ∀ p : Cell, 0 ≤ h (p.1 + (n0.1.val : ℤ) - 1, p.2 + (n0.2.val : ℤ) - 1) →
        step f x p = y p := by
  refine ⟨sol f n0 h y, ?_, ?_⟩
  · intro q hq
    rw [sol]; simp only [hq, ↓reduceDIte]
  · intro p hp
    obtain ⟨q, hqdef⟩ : ∃ q : Cell, q = (p.1 + (n0.1.val : ℤ) - 1, p.2 + (n0.2.val : ℤ) - 1) :=
      ⟨_, rfl⟩
    have hpq : p = (q.1 - (n0.1.val : ℤ) + 1, q.2 - (n0.2.val : ℤ) + 1) := by
      rw [hqdef]; ext <;> dsimp only <;> ring
    rw [← hqdef] at hp
    have hq0 : ¬ h q < 0 := not_lt.2 hp
    -- the window used in the definition of `sol` at `q`
    obtain ⟨w, hw⟩ : ∃ w : Window, w = fun n =>
        if hlt : h (q.1 - (n0.1.val : ℤ) + 1 + (n.1.val : ℤ) - 1,
                    q.2 - (n0.2.val : ℤ) + 1 + (n.2.val : ℤ) - 1) < h q then
          sol f n0 h y (q.1 - (n0.1.val : ℤ) + 1 + (n.1.val : ℤ) - 1,
                          q.2 - (n0.2.val : ℤ) + 1 + (n.2.val : ℤ) - 1)
        else false := ⟨_, rfl⟩
    have hval : sol f n0 h y q = xor (y p) (f w) := by
      rw [sol]; simp only [hq0, ↓reduceDIte]; rw [hw, hpq]
    have hcell0 : (q.1 - (n0.1.val : ℤ) + 1 + (n0.1.val : ℤ) - 1,
        q.2 - (n0.2.val : ℤ) + 1 + (n0.2.val : ℤ) - 1) = q := by
      ext <;> dsimp only <;> ring
    have hw0 : w n0 = false := by
      rw [hw]; simp only [hcell0, lt_irrefl, ↓reduceDIte]
    have hwin : f (window (sol f n0 h y) p)
        = f (Function.update w n0 (sol f n0 h y q)) := by
      apply hf.congr
      intro n hn
      by_cases hnn : n = n0
      · rw [hnn, Function.update_self]
        show sol f n0 h y (p.1 + (n0.1.val : ℤ) - 1, p.2 + (n0.2.val : ℤ) - 1) = _
        rw [← hqdef]
      · rw [Function.update_of_ne hnn]
        have hlt := hh p n hn hnn
        rw [← hqdef] at hlt
        show sol f n0 h y (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1) = w n
        rw [hw, hpq]
        rw [hpq] at hlt
        dsimp only at hlt ⊢
        simp only [hlt, ↓reduceDIte]
    show f (window (sol f n0 h y) p) = y p
    rw [hwin, hf.update, hw0, hval]
    generalize f w = r
    generalize y p = u
    cases r <;> cases u <;> rfl

theorem linRule_congr {N : List (Fin 3 × Fin 3)} {b : Bool} {x x' : Config} {p : Cell}
    (h : ∀ n ∈ N, x (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1)
      = x' (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1)) :
    step (linRule N b) x p = step (linRule N b) x' p := by
  unfold step linRule
  rw [par_congr (w := window x p) (w' := window x' p) h]

/-- Every parity rule on a non-empty set of window cells is surjective. -/
theorem linRule_surjective (N : List (Fin 3 × Fin 3)) (hN : N.Nodup) (hne : N ≠ [])
    (b : Bool) : Function.Surjective (step (linRule N b)) := by
  intro y
  let φ : Fin 3 × Fin 3 → ℤ := fun n => 3 * (n.1.val : ℤ) + (n.2.val : ℤ)
  have hφ : ∀ n m : Fin 3 × Fin 3, φ n = φ m → n = m := by
    intro n m hnm
    have a := n.1.isLt; have b' := n.2.isLt; have c := m.1.isLt; have d := m.2.isLt
    simp only [φ] at hnm
    exact Prod.ext (Fin.ext (by omega)) (Fin.ext (by omega))
  have hne' : N.toFinset.Nonempty := by
    obtain ⟨a, ha⟩ := List.exists_mem_of_ne_nil N hne
    exact ⟨a, List.mem_toFinset.2 ha⟩
  obtain ⟨mt, hmt, hmax⟩ := Finset.exists_max_image N.toFinset φ hne'
  obtain ⟨mb, hmb, hmin⟩ := Finset.exists_min_image N.toFinset φ hne'
  rw [List.mem_toFinset] at hmt hmb
  have hmax' : ∀ n ∈ N, n ≠ mt → φ n < φ mt := fun n hn hnm =>
    lt_of_le_of_ne (hmax n (List.mem_toFinset.2 hn)) (fun e => hnm (hφ _ _ e))
  have hmin' : ∀ n ∈ N, n ≠ mb → φ mb < φ n := fun n hn hnm =>
    lt_of_le_of_ne (hmin n (List.mem_toFinset.2 hn)) (fun e => hnm (hφ _ _ e.symm))
  have hD : φ mb ≤ φ mt := hmin mt (List.mem_toFinset.2 hmt)
  -- upward half: dead below level `φ mt - φ mb`
  obtain ⟨xu, hu0, hu⟩ := half (linRule N b) N mt (linRule_permutive N hN b mt hmt)
    (fun q => 3 * q.1 + q.2 - (φ mt - φ mb))
    (by
      intro p n hn hnm
      have := hmax' n hn hnm
      simp only [φ] at this ⊢
      omega) y
  -- downward half: dead from level 0 upwards
  obtain ⟨xd, hd0, hd⟩ := half (linRule N b) N mb (linRule_permutive N hN b mb hmb)
    (fun q => -(3 * q.1 + q.2) - 1)
    (by
      intro p n hn hnm
      have := hmin' n hn hnm
      simp only [φ] at this ⊢
      omega) y
  refine ⟨fun q => if 0 ≤ 3 * q.1 + q.2 then xu q else xd q, ?_⟩
  funext p
  simp only [φ] at hu0 hu hd0 hd hmax' hmin' hD
  by_cases hcase : 0 ≤ 3 * (p.1 + (mb.1.val : ℤ) - 1) + (p.2 + (mb.2.val : ℤ) - 1)
  · -- all cells of the window that matter are at level ≥ 0
    rw [← hu p (by omega)]
    apply linRule_congr
    intro n hn
    have : 0 ≤ 3 * (p.1 + (n.1.val : ℤ) - 1) + (p.2 + (n.2.val : ℤ) - 1) := by
      by_cases hnm : n = mb
      · subst hnm; exact hcase
      · have := hmin' n hn hnm; omega
    simp only [this, ↓reduceIte]
  · rw [← hd p (by omega)]
    apply linRule_congr
    intro n hn
    by_cases hl : 0 ≤ 3 * (p.1 + (n.1.val : ℤ) - 1) + (p.2 + (n.2.val : ℤ) - 1)
    · simp only [hl, ↓reduceIte]
      have hle : φ n ≤ φ mt := hmax n (List.mem_toFinset.2 hn)
      simp only [φ] at hle
      rw [hu0 _ (by omega), hd0 _ (by omega)]
    · simp only [hl, ↓reduceIte]

end GardenOfEden
