# Von Neumann neighbourhood in every dimension: checks

Claim: on the von Neumann neighbourhood of Z^m (the 2m nearest cells), for every m >= 1, exactly six
two-state outer-totalistic rules have no Garden of Eden: f(c,s) = c, 1+c, s, s+1, s+c, s+c+1 (mod 2).
The proof is in the document "Six rules without a Garden of Eden: the von Neumann neighbourhood in every dimension", here as `WRITEUP.md`.
Its last part (every neighbourhood with at most 8 cells) is checked by the files in `../small-neighbourhoods/`.

- `python3 verify_certificates.py certificates_m3.json` (and `certificates_m4.json`): independent of the proof.
  Rechecks all 16,384 rules in dimension 3, all 262,144 in dimension 4 and all 4,194,304 in dimension 5
  (`certificates_m5.json`, about a minute) from explicit pattern pairs.
- `python3 check_lemma.py`: exhaustive check of the final algebraic step for m = 1..6.
- `python3 check_identity.py`: brute-force check of the sum-of-squares identity behind the mirror lemma (m = 2).
- `gcc -O3 -o check_step2 check_step2.c && ./check_step2 0111010001`: brute force over 2^26 configurations of the
  quantity used in Step 2 (m = 2) for a rule given as f(0,0..4) f(1,0..4). It is never negative, and for rules
  c + u(s) it is zero exactly when levels 1 and 2 of u vanish.
- `gcc -O2 -o exact_1d exact_1d.c && ./exact_1d 3 "1,-1,3,-3" 01110 10001`: exact test of one rule on the line
  with any neighbourhood (arguments: radius, offsets, f(0,s) for s=0..k, f(1,s) for s=0..k).
- `line_scan_radius7.log`: scan of all 118 symmetric line neighbourhoods inside [-7,7] with at most 10 cells.
  Rules were first filtered by the pair identities of the earlier document (`../life-like-rules/WRITEUP.md`) (a proved necessary condition),
  and every rule that passed was put through the exact test. No rule beyond the six is surjective.

Python needs only its standard library. Worked out by Claude, December 2026. Not peer reviewed.
