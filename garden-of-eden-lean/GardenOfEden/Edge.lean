import GardenOfEden.Basic

/-!
# A surjective five-cell rule that is permutive in no cell

Fukś and Skelton (2012) showed that a two-dimensional rule which is permutive
in a cell that a straight line can cut off from the rest of the neighbourhood
("slice permutive") is surjective, and asked whether a truly two-dimensional
five-cell binary rule can be surjective without being slice permutive.

Here is one, on the P pentomino.  With `u, p` the top row, `m, q` the middle
row and `d` the bottom cell,

    new state = (if p then u else m) xor (q and d).

It depends on all five cells, flipping any single cell fails to change the
result for some window (so it is permutive in no cell at all), and it is
surjective.  The proof builds a preimage column by column from the right; the
new column is found by solving a chain of equations whose shape depends on the
column already built (`seg`).
-/

namespace GardenOfEden

/-- The rule, on the cells (0,0), (0,1), (1,0), (1,1), (2,0) of the window. -/
def muxRule (w : Window) : Bool :=
  xor (xor (w (1, 0) && !w (0, 1)) (w (0, 0) && w (0, 1))) (w (1, 1) && w (2, 0))

/-- What the rule computes along one column `X`, given the column `A` to its right. -/
def colEq (X A : ℤ → Bool) (i : ℤ) : Bool :=
  xor (xor (X i && !A (i - 1)) (X (i - 1) && A (i - 1))) (A i && X (i + 1))

theorem step_muxRule (x : Config) (i j : ℤ) :
    step muxRule x (i, j) = colEq (fun r => x (r, j - 1)) (fun r => x (r, j)) i := by
  simp only [step, muxRule, window, colEq]
  norm_num
  ring_nf

/-- Whatever the column `A` is, any finite stretch of targets `t` can be met,
with the value just above the stretch prescribed. -/
theorem seg (A t : ℤ → Bool) (lo : ℤ) : ∀ m : ℕ, ∀ b : Bool,
    ∃ X : ℤ → Bool, X (lo + m) = b ∧ ∀ i, lo ≤ i → i < lo + m → colEq X A i = t i := by
  intro m
  induction m using Nat.strong_induction_on with
  | _ m ih =>
    intro b
    rcases m with _ | k
    · exact ⟨fun _ => b, rfl, fun i h1 h2 => by simp at h2; omega⟩
    · obtain ⟨r, hr⟩ : ∃ r : ℤ, r = lo + k := ⟨_, rfl⟩
      obtain ⟨c, hc⟩ : ∃ c : Bool, c = xor (t r) (A r && b) := ⟨_, rfl⟩
      have htop : lo + ((k + 1 : ℕ) : ℤ) = r + 1 := by push_cast; omega
      rw [htop]
      by_cases hA : A (r - 1) = true
      · rcases k with _ | j
        · -- a single row: the equation fixes the cell below the stretch
          have hrlo : r = lo := by simpa using hr
          obtain ⟨X, hX⟩ : ∃ X : ℤ → Bool, X = fun i => if i = r + 1 then b else c := ⟨_, rfl⟩
          have e1 : X (r + 1) = b := by rw [hX]; simp
          have e2 : X r = c := by
            rw [hX]; show (if r = r + 1 then b else c) = c
            split_ifs <;> first | rfl | omega
          have e3 : X (r - 1) = c := by
            rw [hX]; show (if r - 1 = r + 1 then b else c) = c
            split_ifs <;> first | rfl | omega
          refine ⟨X, e1, ?_⟩
          intro i h1 h2
          have hi : i = r := by omega
          subst hi
          simp only [colEq, hA, e1, e2, e3, hc]
          cases t i <;> cases A i <;> cases b <;> rfl
        · obtain ⟨X0, hX0, hrows⟩ := ih j (by omega) c
          have hX0' : X0 (r - 1) = c := by
            rw [← hX0]; congr 1; push_cast at hr; omega
          obtain ⟨v, hv⟩ : ∃ v : Bool, v = xor (t (r - 1))
            (xor (X0 (r - 1) && !A (r - 1 - 1)) (X0 (r - 1 - 1) && A (r - 1 - 1))) := ⟨_, rfl⟩
          obtain ⟨X, hX⟩ : ∃ X : ℤ → Bool,
            X = fun i => if i = r + 1 then b else if i = r then v else X0 i := ⟨_, rfl⟩
          have e1 : X (r + 1) = b := by rw [hX]; simp
          have e2 : X r = v := by
            rw [hX]; show (if r = r + 1 then b else if r = r then v else X0 r) = v
            split_ifs <;> first | rfl | omega
          have e3 : ∀ i, i < r → X i = X0 i := by
            intro i hi
            rw [hX]; show (if i = r + 1 then b else if i = r then v else X0 i) = X0 i
            split_ifs <;> first | rfl | omega
          refine ⟨X, e1, ?_⟩
          intro i h1 h2
          by_cases hir : i = r
          · subst hir
            simp only [colEq, hA, e1, e2, e3 (i - 1) (by omega), hX0', hc]
            cases t i <;> cases A i <;> cases b <;> cases v <;> rfl
          · by_cases hir1 : i = r - 1
            · subst hir1
              have e4 : X (r - 1 + 1) = v := by rw [← e2]; congr 1; omega
              simp only [colEq, hA, e4, e3 (r - 1) (by omega), e3 (r - 1 - 1) (by omega), hv]
              cases t (r - 1) <;> cases X0 (r - 1) <;> cases A (r - 1 - 1) <;>
                cases X0 (r - 1 - 1) <;> rfl
            · have := hrows i h1 (by push_cast at hr; omega)
              simp only [colEq] at this ⊢
              rw [e3 i (by omega), e3 (i - 1) (by omega), e3 (i + 1) (by omega)]
              exact this
      · have hA' : A (r - 1) = false := by simpa using hA
        obtain ⟨X0, hX0, hrows⟩ := ih k (by omega) c
        rw [← hr] at hX0 hrows
        obtain ⟨X, hX⟩ : ∃ X : ℤ → Bool, X = fun i => if i = r + 1 then b else X0 i := ⟨_, rfl⟩
        have e1 : X (r + 1) = b := by rw [hX]; simp
        have e3 : ∀ i, i ≤ r → X i = X0 i := by
          intro i hi
          rw [hX]; show (if i = r + 1 then b else X0 i) = X0 i
          split_ifs <;> first | rfl | omega
        refine ⟨X, e1, ?_⟩
        intro i h1 h2
        by_cases hir : i = r
        · subst hir
          simp only [colEq, hA', e1, e3 i le_rfl, e3 (i - 1) (by omega), hX0, hc]
          cases t i <;> cases A i <;> cases b <;> cases X0 (i - 1) <;> rfl
        · have := hrows i h1 (by omega)
          simp only [colEq] at this ⊢
          rw [e3 i (by omega), e3 (i - 1) (by omega), e3 (i + 1) (by omega)]
          exact this

/-- Every finite square of targets has a preimage. -/
theorem box (y : Config) (n : ℕ) : ∀ k : ℕ, ∃ x : Config, ∀ i j : ℤ,
    -(n : ℤ) ≤ i → i ≤ n → (n : ℤ) - k < j → j ≤ n → step muxRule x (i, j) = y (i, j) := by
  intro k
  induction k with
  | zero => exact ⟨fun _ => false, fun i j _ _ h3 h4 => by simp at h3; omega⟩
  | succ k ih =>
    obtain ⟨x, hx⟩ := ih
    set j0 : ℤ := (n : ℤ) - k with hj0
    obtain ⟨X, -, hX⟩ := seg (fun r => x (r, j0)) (fun r => y (r, j0)) (-(n : ℤ)) (2 * n + 1) false
    refine ⟨fun p => if p.2 = j0 - 1 then X p.1 else x p, ?_⟩
    intro i j h1 h2 h3 h4
    push_cast at h3
    rw [step_muxRule]
    by_cases hj : j = j0
    · subst hj
      have := hX i h1 (by push_cast; omega)
      simp only [colEq] at this ⊢
      simp only [if_true, show ¬ (j0 = j0 - 1) by omega, if_false]
      exact this
    · have := hx i j h1 h2 (by omega) h4
      rw [step_muxRule] at this
      simp only [colEq] at this ⊢
      simp only [show ¬ (j - 1 = j0 - 1) by omega, show ¬ (j = j0 - 1) by omega, if_false]
      exact this

/-- The rule is surjective: it has no Garden of Eden. -/
theorem muxRule_surjective : Function.Surjective (step muxRule) := by
  intro y
  let S : ℕ → Set Config := fun n =>
    {x | ∀ p : Cell, -(n : ℤ) ≤ p.1 → p.1 ≤ n → -(n : ℤ) ≤ p.2 → p.2 ≤ n → step muxRule x p = y p}
  have hmono : ∀ n, S (n + 1) ⊆ S n := by
    intro n x hx p h1 h2 h3 h4
    exact hx p (by push_cast; linarith) (by push_cast; linarith) (by push_cast; linarith)
      (by push_cast; linarith)
  have hne : ∀ n, (S n).Nonempty := by
    intro n
    obtain ⟨x, hx⟩ := box y n (2 * n + 1)
    exact ⟨x, fun p h1 h2 h3 h4 => hx p.1 p.2 h1 h2 (by push_cast; linarith) h4⟩
  have hcl : ∀ n, IsClosed (S n) := by
    intro n
    have e : S n = ⋂ p : Cell, {x | -(n : ℤ) ≤ p.1 → p.1 ≤ n → -(n : ℤ) ≤ p.2 → p.2 ≤ n →
        step muxRule x p = y p} := by
      ext x; simp [S]
    rw [e]
    apply isClosed_iInter
    intro p
    by_cases hp : -(n : ℤ) ≤ p.1 ∧ p.1 ≤ n ∧ -(n : ℤ) ≤ p.2 ∧ p.2 ≤ n
    · obtain ⟨h1, h2, h3, h4⟩ := hp
      simp only [h1, h2, h3, h4, forall_true_left]
      have hcont : Continuous (fun x : Config => step muxRule x p) := by
        have hw : Continuous (fun x : Config => window x p) :=
          continuous_pi fun n => continuous_apply _
        exact (continuous_of_discreteTopology (f := muxRule)).comp hw
      exact isClosed_eq hcont continuous_const
    · have : {x : Config | -(n : ℤ) ≤ p.1 → p.1 ≤ n → -(n : ℤ) ≤ p.2 → p.2 ≤ n →
          step muxRule x p = y p} = Set.univ := by
        ext x
        simp only [Set.mem_ofPred_eq, Set.mem_univ, iff_true]
        intro h1 h2 h3 h4
        exact absurd ⟨h1, h2, h3, h4⟩ hp
      rw [this]; exact isClosed_univ
  obtain ⟨x, hx⟩ := IsCompact.nonempty_iInter_of_sequence_nonempty_isCompact_isClosed S hmono hne
    (hcl 0).isCompact hcl
  refine ⟨x, ?_⟩
  funext p
  rw [Set.mem_iInter] at hx
  have hb1 := neg_abs_le p.1
  have hb2 := le_abs_self p.1
  have hb3 := neg_abs_le p.2
  have hb4 := le_abs_self p.2
  refine hx (p.1.natAbs + p.2.natAbs) p ?_ ?_ ?_ ?_ <;>
    · push_cast [Int.natCast_natAbs]
      have := abs_nonneg p.1
      have := abs_nonneg p.2
      linarith

/-- Flipping the window cell `n` always changes the result. -/
def PermutiveAt (f : Window → Bool) (n : Fin 3 × Fin 3) : Prop :=
  ∀ w : Window, f (Function.update w n (!w n)) ≠ f w

/-- The rule really looks at the window cell `n`. -/
def DependsOn (f : Window → Bool) (n : Fin 3 × Fin 3) : Prop :=
  ∃ w : Window, f (Function.update w n (!w n)) ≠ f w

/-- The rule is permutive in no cell at all, in particular in none that a
line can cut off, so it is not slice permutive. -/
theorem muxRule_not_permutive : ∀ n : Fin 3 × Fin 3, ¬ PermutiveAt muxRule n := by
  unfold PermutiveAt
  decide +kernel

/-- It depends on exactly the five cells of the P pentomino. -/
theorem muxRule_dependsOn : ∀ n : Fin 3 × Fin 3,
    DependsOn muxRule n ↔ n ∈ [((0 : Fin 3), (0 : Fin 3)), (0, 1), (1, 0), (1, 1), (2, 0)] := by
  unfold DependsOn
  decide +kernel

end GardenOfEden

#print axioms GardenOfEden.muxRule_surjective
#print axioms GardenOfEden.muxRule_not_permutive
#print axioms GardenOfEden.muxRule_dependsOn
