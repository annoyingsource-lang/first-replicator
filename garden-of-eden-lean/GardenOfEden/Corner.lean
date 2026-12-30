import GardenOfEden.Totalistic

/-!
# Rules that change with the cell itself

If all neighbours lie strictly on one side of a line through the centre, an
outer-totalistic rule whose value always changes with the state of the cell
itself is surjective: order the cells by their distance along the normal of
that line; then each cell is the last one its own window looks at, so a
predecessor can be filled in from any starting level upwards
(`half`), and a compactness argument lets the starting level go to minus
infinity.
-/

namespace GardenOfEden

theorem otRule_permutive (N : List (Fin 3 × Fin 3)) (hc : (1, 1) ∉ N) (k : ℕ)
    (hk : N.length ≤ k) (g : Bool → ℕ → Bool) (hg : CenterPerm k g) :
    Permutive (otRule N g) ((1, 1) :: N) (1, 1) := by
  constructor
  · intro w w' h
    unfold otRule
    rw [h (1, 1) (by simp)]
    congr 1
    apply List.countP_congr
    intro n hn
    rw [h n (by simp [hn])]
  · intro w v
    unfold otRule
    have hcnt : N.countP (fun n => Function.update w (1, 1) v n) = N.countP (fun n => w n) := by
      apply List.countP_congr
      intro n hn
      rw [Function.update_of_ne]
      rintro rfl; exact hc hn
    rw [Function.update_self, hcnt]
    have hs := hg _ (le_trans List.countP_le_length hk : N.countP (fun n => w n) ≤ k)
    generalize N.countP (fun n => w n) = s at hs
    cases v <;> cases hw : w (1, 1) <;> simp [hs]

/-- All cells of `N` lie strictly on one side of a line through the centre. -/
def IsCorner (N : List (Fin 3 × Fin 3)) : Prop :=
  ∃ w : ℤ × ℤ, ∀ n ∈ N, w.1 * ((n.1.val : ℤ) - 1) + w.2 * ((n.2.val : ℤ) - 1) < 0

theorem centerPerm_surjective (N : List (Fin 3 × Fin 3)) (hc : (1, 1) ∉ N) (hcor : IsCorner N)
    (k : ℕ) (hk : N.length ≤ k) (g : Bool → ℕ → Bool) (hg : CenterPerm k g) :
    Function.Surjective (step (otRule N g)) := by
  obtain ⟨w, hw⟩ := hcor
  intro y
  have hperm := otRule_permutive N hc k hk g hg
  let S : ℕ → Set Config := fun i =>
    {x | ∀ p : Cell, -(i : ℤ) ≤ w.1 * p.1 + w.2 * p.2 → step (otRule N g) x p = y p}
  have hmono : ∀ i, S (i + 1) ⊆ S i := by
    intro i x hx p hp
    exact hx p (by push_cast; linarith)
  have hne : ∀ i, (S i).Nonempty := by
    intro i
    obtain ⟨x, -, hx⟩ := half (otRule N g) ((1, 1) :: N) (1, 1) hperm
      (fun q => w.1 * q.1 + w.2 * q.2 + (i : ℤ))
      (by
        intro p n hn hnc
        have hn' : n ∈ N := by
          rcases List.mem_cons.1 hn with h | h
          · exact absurd h hnc
          · exact h
        have := hw n hn'
        show w.1 * (p.1 + (n.1.val : ℤ) - 1) + w.2 * (p.2 + (n.2.val : ℤ) - 1) + (i : ℤ)
          < w.1 * (p.1 + 1 - 1) + w.2 * (p.2 + 1 - 1) + (i : ℤ)
        linarith) y
    refine ⟨x, fun p hp => hx p ?_⟩
    show 0 ≤ w.1 * (p.1 + 1 - 1) + w.2 * (p.2 + 1 - 1) + (i : ℤ)
    linarith
  have hcl : ∀ i, IsClosed (S i) := by
    intro i
    have e : S i = ⋂ p : Cell,
        {x | -(i : ℤ) ≤ w.1 * p.1 + w.2 * p.2 → step (otRule N g) x p = y p} := by
      ext x; simp [S]
    rw [e]
    apply isClosed_iInter
    intro p
    by_cases hp : -(i : ℤ) ≤ w.1 * p.1 + w.2 * p.2
    · simp only [hp, forall_true_left]
      have hcont : Continuous (fun x : Config => step (otRule N g) x p) := by
        have h1 : Continuous (fun x : Config => window x p) :=
          continuous_pi fun n => continuous_apply _
        exact (continuous_of_discreteTopology (f := otRule N g)).comp h1
      exact isClosed_eq hcont continuous_const
    · simp [hp]
  obtain ⟨x, hx⟩ := IsCompact.nonempty_iInter_of_sequence_nonempty_isCompact_isClosed S hmono hne
    (hcl 0).isCompact hcl
  refine ⟨x, ?_⟩
  funext p
  rw [Set.mem_iInter] at hx
  exact hx (w.1 * p.1 + w.2 * p.2).natAbs p (by rw [Int.natCast_natAbs]; exact neg_abs_le _)

/-- The classification for one shape `N`: the surjective outer-totalistic
rules are the six and, if `N` lies strictly on one side of a line through the
centre, the rules that change with the cell itself. -/
def ShapeStatement (N : List (Fin 3 × Fin 3)) : Prop :=
  ∀ g : Bool → ℕ → Bool, Function.Surjective (step (otRule N g)) ↔
    IsSix N.length g ∨ (IsCorner N ∧ CenterPerm N.length g)

theorem shape_of_corner (N : List (Fin 3 × Fin 3)) (k : ℕ) (hk : N.length = k) (hN : N.Nodup)
    (hne : N ≠ []) (hc : (1, 1) ∉ N) (hcor : IsCorner N)
    (data : List ((ℕ × ℕ × ℕ) × List (ℕ × ℕ))) (order : List ℕ)
    (hd : dataOK N k data = true) (ht : treeOK k true data order 0 0 = true) :
    ShapeStatement N := by
  subst hk
  intro g
  constructor
  · intro hs
    rcases classify N N.length le_rfl true data hd (treeOK_all _ true _ _ ht) g hs with h | h
    · exact Or.inl h
    · exact Or.inr ⟨hcor, h.2⟩
  · rintro (h | h)
    · exact six_surjective N hN hne hc N.length le_rfl g h
    · exact centerPerm_surjective N hc h.1 N.length le_rfl g h.2

theorem shape_of_not_corner (N : List (Fin 3 × Fin 3)) (k : ℕ) (hk : N.length = k)
    (hN : N.Nodup) (hne : N ≠ []) (hc : (1, 1) ∉ N) (hcor : ¬ IsCorner N)
    (data : List ((ℕ × ℕ × ℕ) × List (ℕ × ℕ))) (order : List ℕ)
    (hd : dataOK N k data = true) (ht : treeOK k false data order 0 0 = true) :
    ShapeStatement N := by
  subst hk
  intro g
  constructor
  · intro hs
    rcases classify N N.length le_rfl false data hd (treeOK_all _ false _ _ ht) g hs with h | h
    · exact Or.inl h
    · exact absurd h.1 (by simp)
  · rintro (h | h)
    · exact six_surjective N hN hne hc N.length le_rfl g h
    · exact absurd h.1 hcor

end GardenOfEden
