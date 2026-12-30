import GardenOfEden.Moore
import GardenOfEden.Linear

/-!
# Outer-totalistic rules and their certificates

An outer-totalistic rule looks at the state `c` of a cell and at the number
`s` of live cells among a fixed list `N` of its neighbours. This file proves

* `six_surjective`: the six rules "c", "not c", "s odd", "s even",
  "c + s odd", "c + s even" are surjective;
* `classify`: if a finite table of pattern pairs passes two checks that the
  kernel can evaluate, every other rule has a Garden of Eden.
-/

namespace GardenOfEden

/-- The outer-totalistic rule with table `g` on the neighbours `N`. -/
def otRule (N : List (Fin 3 × Fin 3)) (g : Bool → ℕ → Bool) : Window → Bool :=
  fun w => g (w (1, 1)) (N.countP (fun n => w n))

/-- The six tables. -/
def sixRules : List (Bool → ℕ → Bool) :=
  [fun c _ => c, fun c _ => !c,
   fun _ s => decide (s % 2 = 1), fun _ s => decide (s % 2 = 0),
   fun c s => xor c (decide (s % 2 = 1)), fun c s => xor c (decide (s % 2 = 0))]

/-- `g` agrees with one of the six tables for all neighbour counts up to `k`. -/
def IsSix (k : ℕ) (g : Bool → ℕ → Bool) : Prop :=
  ∃ r ∈ sixRules, ∀ c, ∀ s ≤ k, g c s = r c s

theorem window_center (x : Config) (p : Cell) : window x p (1, 1) = x p := by
  simp [window]

/-- The six rules are surjective. -/
theorem six_surjective (N : List (Fin 3 × Fin 3)) (hN : N.Nodup) (hne : N ≠ [])
    (hc : (1, 1) ∉ N) (k : ℕ) (hk : N.length ≤ k) (g : Bool → ℕ → Bool) (h : IsSix k g) :
    Function.Surjective (step (otRule N g)) := by
  have hcnt : ∀ w : Window, N.countP (fun n => w n) ≤ k :=
    fun w => le_trans List.countP_le_length hk
  obtain ⟨r, hr, h⟩ := h
  simp only [sixRules, List.mem_cons, List.mem_nil_iff, or_false] at hr
  rcases hr with rfl | rfl | rfl | rfl | rfl | rfl
  · intro y
    refine ⟨y, ?_⟩
    funext p
    show g (window y p (1, 1)) _ = y p
    rw [h _ _ (hcnt _), window_center]
  · intro y
    refine ⟨fun p => !y p, ?_⟩
    funext p
    show g (window (fun p => !y p) p (1, 1)) _ = y p
    rw [h _ _ (hcnt _), window_center]
    simp
  · have e : otRule N g = linRule N false := by
      funext w
      show g _ _ = xor false (par N w)
      rw [h _ _ (hcnt w), par_eq_count]
      simp
    rw [e]; exact linRule_surjective N hN hne false
  · have e : otRule N g = linRule N true := by
      funext w
      show g _ _ = xor true (par N w)
      rw [h _ _ (hcnt w), par_eq_count]
      rcases Nat.mod_two_eq_zero_or_one (N.countP fun n => w n) with h' | h' <;> simp [h']
    rw [e]; exact linRule_surjective N hN hne true
  · have e : otRule N g = linRule ((1, 1) :: N) false := by
      funext w
      show g _ _ = xor false (par ((1, 1) :: N) w)
      rw [h _ _ (hcnt w), par_cons, par_eq_count]
      simp
    rw [e]
    exact linRule_surjective _ (List.nodup_cons.2 ⟨hc, hN⟩) (List.cons_ne_nil _ _) false
  · have e : otRule N g = linRule ((1, 1) :: N) true := by
      funext w
      show g _ _ = xor true (par ((1, 1) :: N) w)
      rw [h _ _ (hcnt w), par_cons, par_eq_count]
      rcases Nat.mod_two_eq_zero_or_one (N.countP fun n => w n) with h' | h' <;>
        cases w (1, 1) <;> simp [h']
    rw [e]
    exact linRule_surjective _ (List.nodup_cons.2 ⟨hc, hN⟩) (List.cons_ne_nil _ _) true

/-! ## Tables as numbers -/

/-- Position of the table entry `g c s` in the code of a rule. -/
def idx (k : ℕ) (c : Bool) (s : ℕ) : ℕ := cond c (k + 1) 0 + s

theorem exists_code (L : ℕ) (h : ℕ → Bool) :
    ∃ code : ℕ, code < 2 ^ L ∧ ∀ i < L, code.testBit i = h i := by
  induction L with
  | zero => exact ⟨0, by simp, by simp⟩
  | succ L ih =>
    obtain ⟨c, hc, hb⟩ := ih
    have hp : 2 ^ (L + 1) = 2 ^ L + 2 ^ L := by rw [pow_succ]; ring
    by_cases hL : h L = true
    · refine ⟨2 ^ L + c, by rw [hp]; exact Nat.add_lt_add_left hc _, ?_⟩
      intro i hi
      rcases Nat.lt_succ_iff_lt_or_eq.1 hi with h' | rfl
      · rw [Nat.testBit_two_pow_add_gt h', hb i h']
      · rw [Nat.testBit_two_pow_add_eq, Nat.testBit_lt_two_pow hc, hL]; rfl
    · refine ⟨c, by rw [hp]; exact Nat.lt_add_left _ hc, ?_⟩
      intro i hi
      rcases Nat.lt_succ_iff_lt_or_eq.1 hi with h' | rfl
      · exact hb i h'
      · rw [Nat.testBit_lt_two_pow hc]; simpa using hL

/-- Every table has a code. -/
theorem exists_code_of_table (k : ℕ) (g : Bool → ℕ → Bool) :
    ∃ code : ℕ, code < 2 ^ (2 * k + 2) ∧ ∀ c s, s ≤ k → code.testBit (idx k c s) = g c s := by
  obtain ⟨code, hlt, hb⟩ := exists_code (2 * k + 2) (fun i => g (decide (k + 1 ≤ i)) (i % (k + 1)))
  refine ⟨code, hlt, ?_⟩
  intro c s hs
  cases c
  · have : idx k false s = s := by simp [idx]
    rw [this, hb s (by omega)]
    have h1 : ¬ (k + 1 ≤ s) := by omega
    simp [h1, Nat.mod_eq_of_lt (show s < k + 1 by omega)]
  · have : idx k true s = k + 1 + s := by simp [idx]
    rw [this, hb _ (by omega)]
    simp [Nat.mod_eq_of_lt (show s < k + 1 by omega)]

/-! ## Certificates -/

/-- Cell `(i, j)` of the `K x K` pattern stored in the bits of `x`. -/
def tbit (K x i j : ℕ) : Bool := Nat.testBit x (i * K + j)

/-- The configuration that shows the pattern in the box `[0, K)²` and is dead elsewhere. -/
def cfgOf (K x : ℕ) : Config := fun c =>
  if 0 ≤ c.1 ∧ c.1 < (K : ℤ) ∧ 0 ≤ c.2 ∧ c.2 < (K : ℤ) then tbit K x c.1.toNat c.2.toNat else false

theorem cfgOf_nat (K x i j : ℕ) (hi : i < K) (hj : j < K) :
    cfgOf K x ((i : ℤ), (j : ℤ)) = tbit K x i j := by
  unfold cfgOf
  have : 0 ≤ (i : ℤ) ∧ (i : ℤ) < (K : ℤ) ∧ 0 ≤ (j : ℤ) ∧ (j : ℤ) < (K : ℤ) :=
    ⟨by omega, by omega, by omega, by omega⟩
  simp only [this, and_self, ↓reduceIte, Int.toNat_natCast]

/-- Number of live neighbours of cell `(i, j)` of the pattern, for `1 ≤ i, j`. -/
def cnt (N : List (Fin 3 × Fin 3)) (K x i j : ℕ) : ℕ :=
  N.countP (fun n => tbit K x (i + n.1.val - 1) (j + n.2.val - 1))

/-- The two patterns agree outside the core of the box. -/
def agreeB (K x y : ℕ) : Bool :=
  (List.range K).all fun i => (List.range K).all fun j =>
    (Nat.ble 2 i && Nat.blt (i + 2) K && Nat.ble 2 j && Nat.blt (j + 2) K)
      || (tbit K x i j == tbit K y i j)

/-- The two patterns differ somewhere. -/
def differB (K x y : ℕ) : Bool :=
  (List.range K).any fun i => (List.range K).any fun j => tbit K x i j != tbit K y i j

/-- For every cell that is not on the edge of the box: the table entries the
two patterns use there. The rule sends both patterns to the same image as
soon as its table agrees on each pair. -/
def pairs (N : List (Fin 3 × Fin 3)) (k K x y : ℕ) : List (ℕ × ℕ) :=
  (List.range (K - 2)).flatMap fun i => (List.range (K - 2)).map fun j =>
    (idx k (tbit K x (i + 1) (j + 1)) (cnt N K x (i + 1) (j + 1)),
     idx k (tbit K y (i + 1) (j + 1)) (cnt N K y (i + 1) (j + 1)))

theorem cert_sound (N : List (Fin 3 × Fin 3)) (g : Bool → ℕ → Bool) (K x y : ℕ) (hK : 4 ≤ K)
    (hag : agreeB K x y = true) (hdf : differB K x y = true)
    (hp : ∀ i j, 1 ≤ i → i + 1 < K → 1 ≤ j → j + 1 < K →
      g (tbit K x i j) (cnt N K x i j) = g (tbit K y i j) (cnt N K y i j)) :
    ¬ Function.Surjective (step (otRule N g)) := by
  have h2 : ∀ c, ¬ core K c → cfgOf K x c = cfgOf K y c := by
    intro c hc
    by_cases hb : 0 ≤ c.1 ∧ c.1 < (K : ℤ) ∧ 0 ≤ c.2 ∧ c.2 < (K : ℤ)
    · obtain ⟨c1, c2⟩ := c
      dsimp only at hb hc
      obtain ⟨i, hi⟩ : ∃ i : ℕ, (i : ℤ) = c1 := ⟨c1.toNat, Int.toNat_of_nonneg hb.1⟩
      obtain ⟨j, hj⟩ : ∃ j : ℕ, (j : ℤ) = c2 := ⟨c2.toNat, Int.toNat_of_nonneg hb.2.2.1⟩
      subst hi hj
      rw [cfgOf_nat K x i j (by omega) (by omega), cfgOf_nat K y i j (by omega) (by omega)]
      simp only [agreeB, List.all_eq_true, List.mem_range, Bool.or_eq_true, Bool.and_eq_true,
        Nat.ble_eq, Nat.blt_eq, beq_iff_eq] at hag
      rcases hag i (by omega) j (by omega) with h | h
      · exfalso; apply hc
        unfold core
        dsimp only
        omega
      · exact h
    · unfold cfgOf; simp only [hb, ↓reduceIte]
  refine moore_box (otRule N g) K hK (cfgOf K x) (cfgOf K y) h2 ?_ ?_
  · intro c
    by_cases hin : 1 ≤ c.1 ∧ c.1 + 1 < (K : ℤ) ∧ 1 ≤ c.2 ∧ c.2 + 1 < (K : ℤ)
    · obtain ⟨c1, c2⟩ := c
      dsimp only at hin
      obtain ⟨i, hi⟩ : ∃ i : ℕ, (i : ℤ) = c1 := ⟨c1.toNat, Int.toNat_of_nonneg (by omega)⟩
      obtain ⟨j, hj⟩ : ∃ j : ℕ, (j : ℤ) = c2 := ⟨c2.toNat, Int.toNat_of_nonneg (by omega)⟩
      subst hi hj
      have hwx : ∀ x, otRule N g (window (cfgOf K x) ((i : ℤ), (j : ℤ)))
          = g (tbit K x i j) (cnt N K x i j) := by
        intro x
        have hcell : ∀ n : Fin 3 × Fin 3, window (cfgOf K x) ((i : ℤ), (j : ℤ)) n
            = tbit K x (i + n.1.val - 1) (j + n.2.val - 1) := by
          intro n
          have := n.1.isLt
          have := n.2.isLt
          show cfgOf K x ((i : ℤ) + (n.1.val : ℤ) - 1, (j : ℤ) + (n.2.val : ℤ) - 1) = _
          have e1 : (i : ℤ) + (n.1.val : ℤ) - 1 = ((i + n.1.val - 1 : ℕ) : ℤ) := by omega
          have e2 : (j : ℤ) + (n.2.val : ℤ) - 1 = ((j + n.2.val - 1 : ℕ) : ℤ) := by omega
          rw [e1, e2, cfgOf_nat K x _ _ (by omega) (by omega)]
        unfold otRule cnt
        simp only [hcell]
        simp
      rw [hwx x, hwx y]
      exact hp i j (by omega) (by omega) (by omega) (by omega)
    · congr 1
      funext n
      have := n.1.isLt
      have := n.2.isLt
      show cfgOf K x (c.1 + (n.1.val : ℤ) - 1, c.2 + (n.2.val : ℤ) - 1)
        = cfgOf K y (c.1 + (n.1.val : ℤ) - 1, c.2 + (n.2.val : ℤ) - 1)
      apply h2
      unfold core
      dsimp only
      omega
  · simp only [differB, List.any_eq_true, List.mem_range, bne_iff_ne] at hdf
    obtain ⟨i, hi, j, hj, hd⟩ := hdf
    exact ⟨((i : ℤ), (j : ℤ)), by rw [cfgOf_nat _ _ _ _ hi hj, cfgOf_nat _ _ _ _ hi hj]; exact hd⟩

/-! ## The finite check -/

/-- The table with this code agrees on every pair. -/
def passes (code : ℕ) (ps : List (ℕ × ℕ)) : Bool :=
  ps.all fun pr => code.testBit pr.1 == code.testBit pr.2

/-- `G` agrees with the table `r` for neighbour counts up to `k`. -/
def matchB (k : ℕ) (G r : Bool → ℕ → Bool) : Bool :=
  (List.range (k + 1)).all fun s => (G false s == r false s) && (G true s == r true s)

def sixB (k : ℕ) (G : Bool → ℕ → Bool) : Bool := sixRules.any (matchB k G)

theorem sixB_sound (k : ℕ) (G g : Bool → ℕ → Bool) (h : sixB k G = true)
    (hG : ∀ c s, s ≤ k → G c s = g c s) : IsSix k g := by
  simp only [sixB, List.any_eq_true] at h
  obtain ⟨r, hr, hm⟩ := h
  refine ⟨r, hr, ?_⟩
  intro c s hs
  simp only [matchB, List.all_eq_true, List.mem_range, Bool.and_eq_true, beq_iff_eq] at hm
  have := hm s (by omega)
  rw [← hG c s hs]
  cases c
  · exact this.1
  · exact this.2

/-- What has to hold for a table of certificates: each entry is
`((K, x, y), pairs)`. -/
def dataOK (N : List (Fin 3 × Fin 3)) (k : ℕ) (data : List ((ℕ × ℕ × ℕ) × List (ℕ × ℕ))) : Bool :=
  data.all fun d =>
    Nat.ble 4 d.1.1 && agreeB d.1.1 d.1.2.1 d.1.2.2 && differB d.1.1 d.1.2.1 d.1.2.2 &&
      (pairs N k d.1.1 d.1.2.1 d.1.2.2).all fun pr => pr.1 == pr.2 || d.2.contains pr

/-- In `G`, the value always changes with the state of the cell itself. -/
def cpB (k : ℕ) (G : Bool → ℕ → Bool) : Bool :=
  (List.range (k + 1)).all fun s => G true s != G false s

/-- `G` is one of the six tables, or (if `cp`) changes with the cell itself. -/
def leafB (k : ℕ) (cp : Bool) (G : Bool → ℕ → Bool) : Bool := sixB k G || (cp && cpB k G)

/-- The table with this code is allowed to be surjective (`leafB`), or it
passes a certificate. -/
def codeOK (k : ℕ) (cp : Bool) (data : List ((ℕ × ℕ × ℕ) × List (ℕ × ℕ))) (code : ℕ) : Bool :=
  leafB k cp (fun c s => code.testBit (idx k c s)) || data.any (fun d => passes code d.2)

/-! ### A search tree over partial tables

Checking 262,144 tables one by one is too much for the kernel. Instead the
table entries are fixed one at a time, in a given order; `m` marks the
entries fixed so far and `v` holds their values. A branch stops as soon as
some certificate only involves fixed entries and passes. -/

/-- All pairs lie among the fixed entries and agree there. -/
def decided (m v : ℕ) (ps : List (ℕ × ℕ)) : Bool :=
  ps.all fun pr => m.testBit pr.1 && m.testBit pr.2 && (v.testBit pr.1 == v.testBit pr.2)

def treeOK (k : ℕ) (cp : Bool) (data : List ((ℕ × ℕ × ℕ) × List (ℕ × ℕ))) :
    List ℕ → ℕ → ℕ → Bool
  | [], m, v => data.any (fun d => decided m v d.2)
      || ((List.range (2 * k + 2)).all (fun i => m.testBit i)
          && leafB k cp (fun c s => v.testBit (idx k c s)))
  | b :: rest, m, v => data.any (fun d => decided m v d.2)
      || (treeOK k cp data rest (m ||| 2 ^ b) v
          && treeOK k cp data rest (m ||| 2 ^ b) (v ||| 2 ^ b))

theorem decided_passes (m v code : ℕ) (ps : List (ℕ × ℕ)) (h : decided m v ps = true)
    (hag : ∀ i, m.testBit i = true → code.testBit i = v.testBit i) : passes code ps = true := by
  simp only [decided, List.all_eq_true, Bool.and_eq_true] at h
  simp only [passes, List.all_eq_true]
  intro pr hpr
  obtain ⟨⟨h1, h2⟩, h3⟩ := h pr hpr
  rw [hag _ h1, hag _ h2]
  exact h3

theorem matchB_congr (k : ℕ) (G G' r : Bool → ℕ → Bool) (h : ∀ c s, s ≤ k → G c s = G' c s) :
    matchB k G r = matchB k G' r := by
  have key : ∀ l : List ℕ, (∀ s ∈ l, s ≤ k) →
      l.all (fun s => (G false s == r false s) && (G true s == r true s))
        = l.all (fun s => (G' false s == r false s) && (G' true s == r true s)) := by
    intro l hl
    induction l with
    | nil => rfl
    | cons a t ih =>
      simp only [List.all_cons]
      rw [h false a (hl a (by simp)), h true a (hl a (by simp)),
        ih (fun s hs => hl s (by simp [hs]))]
  exact key _ (fun s hs => by have := List.mem_range.1 hs; omega)

theorem sixB_congr (k : ℕ) (G G' : Bool → ℕ → Bool) (h : ∀ c s, s ≤ k → G c s = G' c s) :
    sixB k G = sixB k G' := by
  unfold sixB
  congr 1
  funext r
  exact matchB_congr k G G' r h

theorem cpB_congr (k : ℕ) (G G' : Bool → ℕ → Bool) (h : ∀ c s, s ≤ k → G c s = G' c s) :
    cpB k G = cpB k G' := by
  have key : ∀ l : List ℕ, (∀ s ∈ l, s ≤ k) →
      l.all (fun s => G true s != G false s) = l.all (fun s => G' true s != G' false s) := by
    intro l hl
    induction l with
    | nil => rfl
    | cons a t ih =>
      simp only [List.all_cons]
      rw [h false a (hl a (by simp)), h true a (hl a (by simp)),
        ih (fun s hs => hl s (by simp [hs]))]
  exact key _ (fun s hs => by have := List.mem_range.1 hs; omega)

theorem leafB_congr (k : ℕ) (cp : Bool) (G G' : Bool → ℕ → Bool)
    (h : ∀ c s, s ≤ k → G c s = G' c s) : leafB k cp G = leafB k cp G' := by
  unfold leafB
  rw [sixB_congr k G G' h, cpB_congr k G G' h]

theorem treeOK_sound (k : ℕ) (cp : Bool) (data : List ((ℕ × ℕ × ℕ) × List (ℕ × ℕ))) (order : List ℕ) :
    ∀ m v : ℕ, treeOK k cp data order m v = true →
      (∀ i, m.testBit i = false → v.testBit i = false) →
      ∀ code : ℕ, (∀ i, m.testBit i = true → code.testBit i = v.testBit i) →
        codeOK k cp data code = true := by
  have hcert : ∀ m v code : ℕ, (data.any (fun d => decided m v d.2)) = true →
      (∀ i, m.testBit i = true → code.testBit i = v.testBit i) →
        codeOK k cp data code = true := by
    intro m v code h hag
    obtain ⟨d, hd, hdec⟩ := List.any_eq_true.1 h
    unfold codeOK
    rw [Bool.or_eq_true]
    right
    exact List.any_eq_true.2 ⟨d, hd, decided_passes m v code d.2 hdec hag⟩
  induction order with
  | nil =>
    intro m v h hinv code hag
    simp only [treeOK, Bool.or_eq_true, Bool.and_eq_true] at h
    rcases h with h | ⟨hall, h6⟩
    · exact hcert m v code h hag
    · unfold codeOK
      rw [Bool.or_eq_true]
      left
      rw [List.all_eq_true] at hall
      rw [leafB_congr k cp _ (fun c s => v.testBit (idx k c s))]
      · exact h6
      · intro c s hs
        apply hag
        apply hall
        rw [List.mem_range]
        cases c <;> simp [idx] <;> omega
  | cons b rest ih =>
    intro m v h hinv code hag
    simp only [treeOK, Bool.or_eq_true, Bool.and_eq_true] at h
    rcases h with h | ⟨hA, hB⟩
    · exact hcert m v code h hag
    · by_cases hb : code.testBit b = true
      · apply ih _ _ hB
        · intro i hi
          rw [Nat.testBit_or, Bool.or_eq_false_iff] at hi
          rw [Nat.testBit_or, hinv i hi.1, hi.2]
          rfl
        · intro i hi
          rw [Nat.testBit_or, Nat.testBit_two_pow]
          rw [Nat.testBit_or, Nat.testBit_two_pow] at hi
          by_cases hib : b = i
          · subst hib; simp [hb]
          · simp only [hib, decide_false, Bool.or_false] at hi ⊢
            exact hag i hi
      · apply ih _ _ hA
        · intro i hi
          rw [Nat.testBit_or, Bool.or_eq_false_iff] at hi
          exact hinv i hi.1
        · intro i hi
          rw [Nat.testBit_or, Nat.testBit_two_pow] at hi
          by_cases hib : b = i
          · subst hib
            rw [Bool.not_eq_true] at hb
            rw [hb]
            by_cases hm : m.testBit b = true
            · rw [← hag b hm, hb]
            · rw [Bool.not_eq_true] at hm
              exact (hinv b hm).symm
          · simp only [hib, decide_false, Bool.or_false] at hi
            exact hag i hi

/-- If the tree check succeeds from the empty table, every table is one of
the six or passes a certificate. -/
theorem treeOK_all (k : ℕ) (cp : Bool) (data : List ((ℕ × ℕ × ℕ) × List (ℕ × ℕ)))
    (order : List ℕ) (h : treeOK k cp data order 0 0 = true) :
    ∀ code : ℕ, codeOK k cp data code = true :=
  fun code => treeOK_sound k cp data order 0 0 h (fun i _ => by simp) code
    (fun i hi => by simp at hi)

/-- The value of `g` always changes with the state of the cell itself. -/
def CenterPerm (k : ℕ) (g : Bool → ℕ → Bool) : Prop := ∀ s ≤ k, g true s = !g false s

/-- If the two finite checks succeed, every surjective rule is one of the
six, or (only if `cp` is set) changes with the cell itself. -/
theorem classify (N : List (Fin 3 × Fin 3)) (k : ℕ) (hNk : N.length ≤ k) (cp : Bool)
    (data : List ((ℕ × ℕ × ℕ) × List (ℕ × ℕ)))
    (hdata : dataOK N k data = true)
    (hall : ∀ code : ℕ, codeOK k cp data code = true)
    (g : Bool → ℕ → Bool) (hs : Function.Surjective (step (otRule N g))) :
    IsSix k g ∨ (cp = true ∧ CenterPerm k g) := by
  obtain ⟨code, hlt, hG⟩ := exists_code_of_table k g
  have hcheck := hall code
  rw [codeOK, Bool.or_eq_true, leafB, Bool.or_eq_true, Bool.and_eq_true] at hcheck
  rcases hcheck with (h6 | ⟨hcp, hperm⟩) | hc
  · exact Or.inl (sixB_sound k _ g h6 hG)
  · refine Or.inr ⟨hcp, ?_⟩
    intro s hs
    simp only [cpB, List.all_eq_true, List.mem_range] at hperm
    have := hperm s (by omega)
    rw [hG true s hs, hG false s hs] at this
    revert this
    cases g true s <;> cases g false s <;> simp
  · exfalso
    rw [List.any_eq_true] at hc
    obtain ⟨d, hd, hpass⟩ := hc
    have hd' := (List.all_eq_true.1 hdata) d hd
    simp only [Bool.and_eq_true, Nat.ble_eq] at hd'
    obtain ⟨⟨⟨hK, hag⟩, hdf⟩, hpr⟩ := hd'
    refine cert_sound N g d.1.1 d.1.2.1 d.1.2.2 hK hag hdf ?_ hs
    intro i j hi1 hi2 hj1 hj2
    have hcx : cnt N d.1.1 d.1.2.1 i j ≤ k := le_trans List.countP_le_length hNk
    have hcy : cnt N d.1.1 d.1.2.2 i j ≤ k := le_trans List.countP_le_length hNk
    have hmem : (idx k (tbit d.1.1 d.1.2.1 i j) (cnt N d.1.1 d.1.2.1 i j),
        idx k (tbit d.1.1 d.1.2.2 i j) (cnt N d.1.1 d.1.2.2 i j))
          ∈ pairs N k d.1.1 d.1.2.1 d.1.2.2 := by
      unfold pairs
      rw [List.mem_flatMap]
      refine ⟨i - 1, List.mem_range.2 (by omega), ?_⟩
      rw [List.mem_map]
      refine ⟨j - 1, List.mem_range.2 (by omega), ?_⟩
      have e1 : i - 1 + 1 = i := by omega
      have e2 : j - 1 + 1 = j := by omega
      rw [e1, e2]
    have hone := (List.all_eq_true.1 hpr) _ hmem
    have hbits : code.testBit (idx k (tbit d.1.1 d.1.2.1 i j) (cnt N d.1.1 d.1.2.1 i j))
        = code.testBit (idx k (tbit d.1.1 d.1.2.2 i j) (cnt N d.1.1 d.1.2.2 i j)) := by
      rw [Bool.or_eq_true] at hone
      rcases hone with h | h
      · rw [beq_iff_eq] at h
        dsimp only at h
        rw [h]
      · rw [List.contains_iff_mem] at h
        have := (List.all_eq_true.1 hpass) _ h
        rw [beq_iff_eq] at this
        exact this
    rw [hG _ _ hcx, hG _ _ hcy] at hbits
    exact hbits

end GardenOfEden
