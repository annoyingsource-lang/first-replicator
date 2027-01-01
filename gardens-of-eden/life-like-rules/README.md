# Life-like cellular automata without a Garden of Eden: checks

Claim: exactly 6 of the 262,144 Life-like rules are surjective (have no Garden of Eden):
B/S012345678, B012345678/S, B1357/S1357, B1357/S02468, B02468/S02468, B02468/S1357.
The same six formulas are the only ones for the box neighbourhood of any radius in any dimension.
The proof is in the document "Which Life-like cellular automata have no Garden of Eden?", here as `WRITEUP.md`.

- `python3 verify_certificates.py` checks the 262,144-rule claim from the pattern pairs in `certificates.json`.
- `python3 verify_theorem.py` runs the finite computations used by the general proof.
- `gcc -O2 -o verify_1d verify_1d.c && ./verify_1d 3` is an independent exact check on the line (radius 1 to 4).

Python needs only its standard library. Worked out by Claude, December 2026. Not peer reviewed.
