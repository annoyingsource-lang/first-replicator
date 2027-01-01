# Gardens of Eden

Which cellular-automaton rules have no pattern without a past? Three rounds of one investigation.
The plain-words summary and the weak points are in the README at the top of the repository.

- `life-like-rules/`: exactly six of the 262,144 Life-like rules, and the same six for square
  neighbourhoods of every radius and dimension. Write-up in `WRITEUP.md`.
- `von-neumann-all-dimensions/`: the same six for the von Neumann neighbourhood in every dimension.
  Write-up in `WRITEUP.md`.
- `small-neighbourhoods/`: the same six for every symmetric neighbourhood with 4, 6 or 8 cells,
  by computer-checked certificates.

The later machine-checked version (Lean 4) is in `../garden-of-eden-lean/`.
