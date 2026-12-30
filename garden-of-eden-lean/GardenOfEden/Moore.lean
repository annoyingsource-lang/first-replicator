import GardenOfEden.Basic

/-!
# Moore's Garden of Eden theorem (3x3 window, square grid, two states)

If two configurations differ, agree outside a bounded box, and have the same
image, then the automaton is not surjective. The proof is the classical
counting argument, made explicit: tile a big square by `K x K` boxes, replace
every copy of one twin by the other (this does not change the image), and
count the patterns that are left.
-/

namespace GardenOfEden

open Classical

/-! ## Arithmetic -/

theorem pow_succ_ge (a k : ℕ) : a ^ (k + 1) + (k + 1) * a ^ k ≤ (a + 1) ^ (k + 1) := by
  induction k with
  | zero => simp
  | succ k ih =>
    have e : (a + 1) * (a ^ (k + 1) + (k + 1) * a ^ k)
        = a ^ (k + 1 + 1) + (k + 1 + 1) * a ^ (k + 1) + (k + 1) * a ^ k := by ring
    calc a ^ (k + 1 + 1) + (k + 1 + 1) * a ^ (k + 1)
        ≤ (a + 1) * (a ^ (k + 1) + (k + 1) * a ^ k) := by rw [e]; exact Nat.le_add_right _ _
      _ ≤ (a + 1) * (a + 1) ^ (k + 1) := Nat.mul_le_mul_left _ ih
      _ = (a + 1) ^ (k + 1 + 1) := by ring

theorem two_mul_pred_pow (M : ℕ) (hM : 1 ≤ M) : 2 * (M - 1) ^ M ≤ M ^ M := by
  obtain ⟨a, rfl⟩ : ∃ a, M = a + 1 := ⟨M - 1, by omega⟩
  have h1 := pow_succ_ge a a
  have h2 : a ^ (a + 1) ≤ (a + 1) * a ^ a := by
    rw [pow_succ, mul_comm]; exact Nat.mul_le_mul_right _ (Nat.le_succ a)
  simp only [Nat.add_sub_cancel]
  linarith

/-- The counting inequality behind Moore's theorem. -/
theorem count_lt (K : ℕ) (hK : 1 ≤ K) :
    (2 ^ (K * K) - 1) ^ ((4 * K * 2 ^ (K * K)) * (4 * K * 2 ^ (K * K)))
      < 2 ^ ((4 * K * 2 ^ (K * K) * K - 2) * (4 * K * 2 ^ (K * K) * K - 2)) := by
  obtain ⟨M, hM⟩ : ∃ M, M = 2 ^ (K * K) := ⟨_, rfl⟩
  rw [← hM]
  obtain ⟨n, hn⟩ : ∃ n, n = 4 * K * M := ⟨_, rfl⟩
  rw [← hn]
  have hM1 : 1 ≤ M := by rw [hM]; exact Nat.one_le_two_pow
  obtain ⟨e, he⟩ : ∃ e, e = 4 * K * n := ⟨_, rfl⟩
  have hnn : n * n = M * e := by rw [he, hn]; ring
  have h1 : 2 ^ e * (M - 1) ^ (n * n) ≤ 2 ^ (K * K * (n * n)) := by
    calc 2 ^ e * (M - 1) ^ (n * n) = (2 * (M - 1) ^ M) ^ e := by
          rw [hnn, mul_pow, ← pow_mul]
      _ ≤ (M ^ M) ^ e := Nat.pow_le_pow_left (two_mul_pred_pow M hM1) e
      _ = 2 ^ (K * K * (n * n)) := by rw [hnn, ← pow_mul, pow_mul 2 (K * K) (M * e), ← hM]
  have hu : 2 ≤ n * K := by
    have : 4 ≤ n := by
      rw [hn]; nlinarith
    nlinarith
  obtain ⟨v, hv⟩ : ∃ v, n * K = v + 2 := ⟨n * K - 2, by omega⟩
  have h2 : K * K * (n * n) < (n * K - 2) * (n * K - 2) + e := by
    have e1 : K * K * (n * n) = (n * K) * (n * K) := by ring
    have e2 : e = 4 * (n * K) := by rw [he]; ring
    rw [e1, e2, hv]
    simp only [Nat.add_sub_cancel]
    nlinarith
  have h3 : 2 ^ e * (M - 1) ^ (n * n) < 2 ^ e * 2 ^ ((n * K - 2) * (n * K - 2)) := by
    calc 2 ^ e * (M - 1) ^ (n * n) ≤ 2 ^ (K * K * (n * n)) := h1
      _ < 2 ^ ((n * K - 2) * (n * K - 2) + e) := Nat.pow_lt_pow_right (by norm_num) h2
      _ = 2 ^ e * 2 ^ ((n * K - 2) * (n * K - 2)) := by rw [pow_add, mul_comm]
  exact Nat.lt_of_mul_lt_mul_left h3

/-! ## Division with remainder along one axis -/

theorem dm_unique {k q t c : ℤ} (hk : 0 < k) (h : c + k * t = q) (h0 : 0 ≤ c) (h1 : c < k) :
    q / k = t ∧ q % k = c :=
  (Int.ediv_emod_unique hk).2 ⟨h, h0, h1⟩

/-- A cell next to `a` is either in the same tile, at the shifted place, or it
lies in the outer ring of its tile and `a` lies on the edge of its own. -/
theorem nb1 {k : ℤ} (hk : 4 ≤ k) (q a : ℤ) (h1 : a - 1 ≤ q) (h2 : q ≤ a + 1) :
    (q / k = a / k ∧ q % k - a % k = q - a) ∨
    (¬ (2 ≤ q % k ∧ q % k < k - 2) ∧ ¬ (1 ≤ a % k ∧ a % k < k - 1)) := by
  have hk0 : 0 < k := by omega
  have e := Int.emod_add_mul_ediv a k
  have c0 := Int.emod_nonneg a (ne_of_gt hk0)
  have c1 := Int.emod_lt_of_pos a hk0
  generalize a % k = c at *
  generalize a / k = t at *
  by_cases hin : 0 ≤ c + (q - a) ∧ c + (q - a) < k
  · left
    obtain ⟨r1, r2⟩ := dm_unique (q := q) (t := t) (c := c + (q - a)) hk0 (by linarith) hin.1 hin.2
    exact ⟨r1, by rw [r2]; ring⟩
  · right
    rcases (show c + (q - a) = -1 ∨ c + (q - a) = k by omega) with h | h
    · obtain ⟨_, r2⟩ := dm_unique (q := q) (t := t - 1) (c := k - 1) hk0 (by linarith) (by omega) (by omega)
      rw [r2]; constructor <;> omega
    · obtain ⟨_, r2⟩ := dm_unique (q := q) (t := t + 1) (c := 0) hk0 (by linarith) (by omega) (by omega)
      rw [r2]; constructor <;> omega

theorem nb2 {k : ℤ} (hk : 4 ≤ k) (q a : ℤ) (h1 : a - 1 ≤ q) (h2 : q ≤ a + 1)
    (hb : ¬ (1 ≤ a % k ∧ a % k < k - 1)) : ¬ (2 ≤ q % k ∧ q % k < k - 2) := by
  have hk0 : 0 < k := by omega
  have c0 := Int.emod_nonneg a (ne_of_gt hk0)
  have c1 := Int.emod_lt_of_pos a hk0
  rcases nb1 hk q a h1 h2 with ⟨_, r⟩ | ⟨r, _⟩
  · omega
  · exact r

theorem fin_of_int {m : ℕ} (a : ℤ) (h0 : 0 ≤ a) (h1 : a < m) : ∃ i : Fin m, (i.val : ℤ) = a :=
  ⟨⟨a.toNat, by omega⟩, by simp [Int.toNat_of_nonneg h0]⟩

/-! ## Tiles -/

/-- The inner part of a `K x K` box: at distance at least 2 from its edge. -/
def core (K : ℕ) (c : Cell) : Prop :=
  2 ≤ c.1 ∧ c.1 < (K : ℤ) - 2 ∧ 2 ≤ c.2 ∧ c.2 < (K : ℤ) - 2

def inbox (K : ℕ) (c : Cell) : Prop :=
  0 ≤ c.1 ∧ c.1 < (K : ℤ) ∧ 0 ≤ c.2 ∧ c.2 < (K : ℤ)

/-- Tile `t` of `z` shows the pattern `Y`. -/
def isY (K : ℕ) (Y z : Config) (t : Cell) : Prop :=
  ∀ c, inbox K c → z ((K : ℤ) * t.1 + c.1, (K : ℤ) * t.2 + c.2) = Y c

/-- Replace every tile that shows `Y` by `X`. -/
noncomputable def norm (K : ℕ) (X Y z : Config) : Config := fun q =>
  if isY K Y z (q.1 / (K : ℤ), q.2 / (K : ℤ)) then X (q.1 % (K : ℤ), q.2 % (K : ℤ)) else z q

section
variable (f : Window → Bool) (K : ℕ) (hK : 4 ≤ K) (X Y : Config)
  (h2 : ∀ c, ¬ core K c → X c = Y c)
  (h3 : ∀ c, f (window X c) = f (window Y c))

include hK in
theorem isY_cell (z : Config) (q : Cell) (h : isY K Y z (q.1 / (K : ℤ), q.2 / (K : ℤ))) :
    z q = Y (q.1 % (K : ℤ), q.2 % (K : ℤ)) := by
  have hk0 : (0 : ℤ) < K := by omega
  have := h (q.1 % (K : ℤ), q.2 % (K : ℤ))
    ⟨Int.emod_nonneg _ (ne_of_gt hk0), Int.emod_lt_of_pos _ hk0,
     Int.emod_nonneg _ (ne_of_gt hk0), Int.emod_lt_of_pos _ hk0⟩
  simp only [Int.mul_ediv_add_emod] at this
  exact this

include hK h2 in
theorem norm_of_not_core (z : Config) (q : Cell)
    (h : ¬ core K (q.1 % (K : ℤ), q.2 % (K : ℤ))) : norm K X Y z q = z q := by
  unfold norm
  split_ifs with hQ
  · rw [h2 _ h, isY_cell K hK Y z q hQ]
  · rfl

include hK in
theorem norm_tile (z : Config) (t c : Cell) (hc : inbox K c) :
    norm K X Y z ((K : ℤ) * t.1 + c.1, (K : ℤ) * t.2 + c.2)
      = if isY K Y z t then X c else z ((K : ℤ) * t.1 + c.1, (K : ℤ) * t.2 + c.2) := by
  have hk0 : (0 : ℤ) < K := by omega
  obtain ⟨a1, a2⟩ := dm_unique (q := (K : ℤ) * t.1 + c.1) (t := t.1) (c := c.1) hk0 (by ring) hc.1 hc.2.1
  obtain ⟨b1, b2⟩ := dm_unique (q := (K : ℤ) * t.2 + c.2) (t := t.2) (c := c.2) hk0 (by ring) hc.2.2.1 hc.2.2.2
  unfold norm
  simp only [a1, a2, b1, b2]

include hK h2 h3 in
/-- Replacing `Y`-tiles by `X`-tiles does not change the image. -/
theorem step_norm (z : Config) : step f (norm K X Y z) = step f z := by
  have hk : (4 : ℤ) ≤ K := by exact_mod_cast hK
  funext p
  unfold step
  have hd : ∀ n : Fin 3, p.1 - 1 ≤ p.1 + (n.val : ℤ) - 1 ∧ p.1 + (n.val : ℤ) - 1 ≤ p.1 + 1 := by
    intro n; have := n.isLt; omega
  have hd' : ∀ n : Fin 3, p.2 - 1 ≤ p.2 + (n.val : ℤ) - 1 ∧ p.2 + (n.val : ℤ) - 1 ≤ p.2 + 1 := by
    intro n; have := n.isLt; omega
  by_cases hP : isY K Y z (p.1 / (K : ℤ), p.2 / (K : ℤ))
  · by_cases hs : (1 ≤ p.1 % (K : ℤ) ∧ p.1 % (K : ℤ) < (K : ℤ) - 1) ∧
        (1 ≤ p.2 % (K : ℤ) ∧ p.2 % (K : ℤ) < (K : ℤ) - 1)
    · -- the whole window lies in the tile of `p`
      have key : ∀ n : Fin 3 × Fin 3,
          ((p.1 + (n.1.val : ℤ) - 1) / (K : ℤ) = p.1 / (K : ℤ) ∧
            (p.1 + (n.1.val : ℤ) - 1) % (K : ℤ) = p.1 % (K : ℤ) + (n.1.val : ℤ) - 1) ∧
          ((p.2 + (n.2.val : ℤ) - 1) / (K : ℤ) = p.2 / (K : ℤ) ∧
            (p.2 + (n.2.val : ℤ) - 1) % (K : ℤ) = p.2 % (K : ℤ) + (n.2.val : ℤ) - 1) := by
        intro n
        constructor
        · rcases nb1 hk _ p.1 (hd n.1).1 (hd n.1).2 with ⟨r1, r2⟩ | ⟨_, r⟩
          · exact ⟨r1, by linarith⟩
          · exact absurd hs.1 r
        · rcases nb1 hk _ p.2 (hd' n.2).1 (hd' n.2).2 with ⟨r1, r2⟩ | ⟨_, r⟩
          · exact ⟨r1, by linarith⟩
          · exact absurd hs.2 r
      have hX : window (norm K X Y z) p = window X (p.1 % (K : ℤ), p.2 % (K : ℤ)) := by
        funext n
        obtain ⟨⟨a1, a2⟩, ⟨b1, b2⟩⟩ := key n
        show norm K X Y z (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1) = _
        unfold norm window
        simp only [a1, a2, b1, b2, hP, ↓reduceIte]
      have hY : window z p = window Y (p.1 % (K : ℤ), p.2 % (K : ℤ)) := by
        funext n
        obtain ⟨⟨a1, a2⟩, ⟨b1, b2⟩⟩ := key n
        show z (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1) = _
        have hQ : isY K Y z ((p.1 + (n.1.val : ℤ) - 1) / (K : ℤ), (p.2 + (n.2.val : ℤ) - 1) / (K : ℤ)) := by
          rw [a1, b1]; exact hP
        have := isY_cell K hK Y z (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1) hQ
        simp only [a2, b2] at this
        exact this
      rw [hX, hY]; exact h3 _
    · -- `p` is on the edge of its tile: the window only meets outer rings
      congr 1
      funext n
      show norm K X Y z (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1)
        = z (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1)
      apply norm_of_not_core K hK X Y h2
      rintro ⟨c1, c2, c3, c4⟩
      rcases not_and_or.1 hs with hb | hb
      · exact nb2 hk _ p.1 (hd n.1).1 (hd n.1).2 hb ⟨c1, c2⟩
      · exact nb2 hk _ p.2 (hd' n.2).1 (hd' n.2).2 hb ⟨c3, c4⟩
  · congr 1
    funext n
    show norm K X Y z (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1)
      = z (p.1 + (n.1.val : ℤ) - 1, p.2 + (n.2.val : ℤ) - 1)
    rcases nb1 hk _ p.1 (hd n.1).1 (hd n.1).2 with ⟨a1, _⟩ | ⟨r, _⟩
    · rcases nb1 hk _ p.2 (hd' n.2).1 (hd' n.2).2 with ⟨b1, _⟩ | ⟨r, _⟩
      · unfold norm
        simp only [a1, b1, hP, ↓reduceIte]
      · apply norm_of_not_core K hK X Y h2
        rintro ⟨_, _, c3, c4⟩; exact r ⟨c3, c4⟩
    · apply norm_of_not_core K hK X Y h2
      rintro ⟨c1, c2, _, _⟩; exact r ⟨c1, c2⟩

include hK h2 in
/-- After the replacement no tile shows `Y`. -/
theorem norm_not_isY (c0 : Cell) (hc0 : X c0 ≠ Y c0) (z : Config) (t : Cell) :
    ¬ isY K Y (norm K X Y z) t := by
  have hcore : core K c0 := by
    by_contra h; exact hc0 (h2 _ h)
  have hbox : inbox K c0 := by
    obtain ⟨a, b, c, d⟩ := hcore
    exact ⟨by omega, by omega, by omega, by omega⟩
  intro hB
  by_cases hP : isY K Y z t
  · have := hB c0 hbox
    simp only [norm_tile K hK X Y z t c0 hbox, hP, ↓reduceIte] at this
    exact hc0 this
  · apply hP
    intro c hc
    have := hB c hc
    simp only [norm_tile K hK X Y z t c hc, hP, ↓reduceIte] at this
    exact this

/-- The tiles of the square `[0, nK)²`. -/
def enc (K n : ℕ) (z : Config) : Fin n × Fin n → (Fin K × Fin K → Bool) :=
  fun t c => z ((K : ℤ) * (t.1.val : ℤ) + (c.1.val : ℤ), (K : ℤ) * (t.2.val : ℤ) + (c.2.val : ℤ))

include hK h2 in
theorem enc_ne (c0 : Cell) (hc0 : X c0 ≠ Y c0) (n : ℕ) (z : Config) (t : Fin n × Fin n) :
    enc K n (norm K X Y z) t ≠ fun c : Fin K × Fin K => Y ((c.1.val : ℤ), (c.2.val : ℤ)) := by
  intro h
  apply norm_not_isY K hK X Y h2 c0 hc0 z ((t.1.val : ℤ), (t.2.val : ℤ))
  intro c hc
  obtain ⟨i, hi⟩ := fin_of_int (m := K) c.1 hc.1 hc.2.1
  obtain ⟨j, hj⟩ := fin_of_int (m := K) c.2 hc.2.2.1 hc.2.2.2
  have := congrFun h (i, j)
  simp only [enc, hi, hj] at this
  exact this

include hK in
theorem enc_cell (n : ℕ) (q : Cell)
    (hq : 0 ≤ q.1 ∧ q.1 < (n : ℤ) * (K : ℤ) ∧ 0 ≤ q.2 ∧ q.2 < (n : ℤ) * (K : ℤ)) :
    ∃ T C, ∀ z : Config, z q = enc K n z T C := by
  have hk0 : (0 : ℤ) < K := by omega
  obtain ⟨T1, hT1⟩ := fin_of_int (m := n) (q.1 / (K : ℤ)) (Int.ediv_nonneg hq.1 hk0.le)
    (Int.ediv_lt_of_lt_mul hk0 hq.2.1)
  obtain ⟨T2, hT2⟩ := fin_of_int (m := n) (q.2 / (K : ℤ)) (Int.ediv_nonneg hq.2.2.1 hk0.le)
    (Int.ediv_lt_of_lt_mul hk0 hq.2.2.2)
  obtain ⟨C1, hC1⟩ := fin_of_int (m := K) (q.1 % (K : ℤ)) (Int.emod_nonneg _ (ne_of_gt hk0))
    (Int.emod_lt_of_pos _ hk0)
  obtain ⟨C2, hC2⟩ := fin_of_int (m := K) (q.2 % (K : ℤ)) (Int.emod_nonneg _ (ne_of_gt hk0))
    (Int.emod_lt_of_pos _ hk0)
  refine ⟨(T1, T2), (C1, C2), fun z => ?_⟩
  simp only [enc, hT1, hT2, hC1, hC2, Int.mul_ediv_add_emod]

include hK in
/-- The image inside the big square, one cell away from its edge, only
depends on the tiles of the square. -/
theorem enc_local (n : ℕ) (z z' : Config) (h : enc K n z = enc K n z') (p : Cell)
    (hp : 1 ≤ p.1 ∧ p.1 + 1 < (n : ℤ) * (K : ℤ) ∧ 1 ≤ p.2 ∧ p.2 + 1 < (n : ℤ) * (K : ℤ)) :
    step f z p = step f z' p := by
  unfold step
  congr 1
  funext m
  show z (p.1 + (m.1.val : ℤ) - 1, p.2 + (m.2.val : ℤ) - 1)
    = z' (p.1 + (m.1.val : ℤ) - 1, p.2 + (m.2.val : ℤ) - 1)
  have h1 := m.1.isLt
  have h2' := m.2.isLt
  obtain ⟨T, C, hTC⟩ := enc_cell K hK n (p.1 + (m.1.val : ℤ) - 1, p.2 + (m.2.val : ℤ) - 1)
    ⟨by omega, by omega, by omega, by omega⟩
  rw [hTC z, hTC z', h]

include hK h2 h3 in
/-- **Moore's theorem**, box form. -/
theorem moore_box (hne : ∃ c, X c ≠ Y c) : ¬ Function.Surjective (step f) := by
  intro hs
  obtain ⟨c0, hc0⟩ := hne
  have hcount := count_lt K (by omega)
  set M := 2 ^ (K * K) with hM
  set n := 4 * K * M with hn
  have hM1 : 1 ≤ M := Nat.one_le_two_pow
  have hnK : 64 ≤ n * K := by
    have : 16 ≤ n := by rw [hn]; nlinarith
    nlinarith
  set m := n * K - 2 with hm
  have hmpos : 0 < m := by omega
  let yw : (Fin m × Fin m → Bool) → Config := fun w p =>
    w (⟨(p.1 - 1).toNat % m, Nat.mod_lt _ hmpos⟩, ⟨(p.2 - 1).toNat % m, Nat.mod_lt _ hmpos⟩)
  choose zw hzw using fun w => hs (yw w)
  let τ : (Fin m × Fin m → Bool) →
      (Fin n × Fin n → {T : Fin K × Fin K → Bool //
        T ≠ fun c : Fin K × Fin K => Y ((c.1.val : ℤ), (c.2.val : ℤ))}) :=
    fun w t => ⟨enc K n (norm K X Y (zw w)) t, enc_ne K hK X Y h2 c0 hc0 n (zw w) t⟩
  have hinj : Function.Injective τ := by
    intro w w' h
    have he : enc K n (norm K X Y (zw w)) = enc K n (norm K X Y (zw w')) := by
      funext t; exact congrArg Subtype.val (congrFun h t)
    funext i
    have hi1 : i.1.val < m := i.1.isLt
    have hi2 : i.2.val < m := i.2.isLt
    have hcast : ((n * K : ℕ) : ℤ) = (n : ℤ) * (K : ℤ) := by push_cast; ring
    have key := enc_local f K hK n _ _ he ((i.1.val : ℤ) + 1, (i.2.val : ℤ) + 1)
      ⟨by omega, by rw [← hcast]; omega, by omega, by rw [← hcast]; omega⟩
    rw [step_norm f K hK X Y h2 h3, step_norm f K hK X Y h2 h3, hzw, hzw] at key
    simp only [yw, add_sub_cancel_right, Int.toNat_natCast, Nat.mod_eq_of_lt hi1,
      Nat.mod_eq_of_lt hi2] at key
    exact key
  have hcard := Fintype.card_le_of_injective τ hinj
  have hsub : Fintype.card {T : Fin K × Fin K → Bool //
      T ≠ fun c : Fin K × Fin K => Y ((c.1.val : ℤ), (c.2.val : ℤ))} = M - 1 := by
    rw [Fintype.card_subtype_compl]
    simp [hM]
  rw [Fintype.card_fun, Fintype.card_fun, hsub] at hcard
  simp only [Fintype.card_prod, Fintype.card_fin, Fintype.card_bool] at hcard
  omega

end

/-- `step` commutes with translations. -/
theorem step_shift (f : Window → Bool) (x : Config) (a b : ℤ) (p : Cell) :
    step f (fun q => x (q.1 - a, q.2 - b)) p = step f x (p.1 - a, p.2 - b) := by
  unfold step
  congr 1
  funext n
  show x (p.1 + (n.1.val : ℤ) - 1 - a, p.2 + (n.2.val : ℤ) - 1 - b)
    = x (p.1 - a + (n.1.val : ℤ) - 1, p.2 - b + (n.2.val : ℤ) - 1)
  congr 1
  ext <;> simp <;> ring

/-- **Moore's Garden of Eden theorem** for two-state cellular automata with a
3x3 window on the square grid: if two different configurations agree outside
a bounded region and have the same image, some configuration has no
predecessor. -/
theorem moore (f : Window → Bool) (X Y : Config) (hne : X ≠ Y) (R : ℕ)
    (hfin : ∀ p : Cell, ((R : ℤ) ≤ |p.1| ∨ (R : ℤ) ≤ |p.2|) → X p = Y p)
    (himg : step f X = step f Y) : ¬ Function.Surjective (step f) := by
  let s : ℤ := (R : ℤ) + 2
  let X' : Config := fun q => X (q.1 - s, q.2 - s)
  let Y' : Config := fun q => Y (q.1 - s, q.2 - s)
  apply moore_box f (2 * R + 4) (by omega) X' Y'
  · intro c hc
    apply hfin
    by_contra hcon
    apply hc
    rw [not_or, not_le, not_le, abs_lt, abs_lt] at hcon
    obtain ⟨⟨a1, a2⟩, ⟨b1, b2⟩⟩ := hcon
    simp only [s] at a1 a2 b1 b2
    refine ⟨by omega, by push_cast; omega, by omega, by push_cast; omega⟩
  · intro c
    have h1 := step_shift f X s s c
    have h2 := step_shift f Y s s c
    unfold step at h1 h2
    show f (window X' c) = f (window Y' c)
    rw [h1, h2]
    exact congrFun himg _
  · obtain ⟨c, hc⟩ := Function.ne_iff.1 hne
    refine ⟨(c.1 + s, c.2 + s), ?_⟩
    show X (c.1 + s - s, c.2 + s - s) ≠ Y (c.1 + s - s, c.2 + s - s)
    simpa using hc

end GardenOfEden
