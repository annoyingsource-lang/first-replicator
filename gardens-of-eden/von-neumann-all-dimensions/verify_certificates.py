"""Independent check of the theorem in one case, using only the Python standard library.

Claim checked: on the von Neumann neighbourhood in dimension m (the 2m nearest cells),
every outer-totalistic two-state rule except six has a Garden of Eden.

The file certificates_m<m>.json holds pairs of patterns (x, y) on a finite set of cells.
x and y differ only inside D, and every cell that can see D has its whole neighbourhood
inside the listed cells, so x and y can be extended identically outside in any way.
If a rule gives x and y the same image, Moore's theorem (1962) says it has a Garden of Eden.
A rule is its table f(c, s): c = own state, s = number of live neighbours.

Run: python3 verify_certificates.py certificates_m3.json
"""
import json, sys

data = json.load(open(sys.argv[1]))
m = data["m"]; k = 2 * m
N = [tuple((s if i == j else 0) for i in range(m)) for j in range(m) for s in (1, -1)]
add = lambda a, b: tuple(p + q for p, q in zip(a, b))

tests = []
for cert in data["certificates"]:
    cells = set(map(tuple, cert["cells"])); D = set(map(tuple, cert["D"]))
    x = set(map(tuple, cert["x"])); y = set(map(tuple, cert["y"]))
    assert x != y and x <= cells and y <= cells and (x ^ y) <= D
    need = set()
    for w in D | {add(c, n) for c in D for n in N}:          # cells whose output could differ
        assert w in cells and all(add(w, n) in cells for n in N)
        e = [(w in p) * (k + 1) + sum(add(w, n) in p for n in N) for p in (x, y)]
        if e[0] != e[1]:
            need.add((min(e), max(e)))                        # these two table entries must agree
    tests.append(sorted(need))

fs = [lambda c, s: c, lambda c, s: 1 - c, lambda c, s: s % 2, lambda c, s: (s + 1) % 2,
      lambda c, s: (s + c) % 2, lambda c, s: (s + c + 1) % 2]
six = {sum(f(c, s) << (c * (k + 1) + s) for c in (0, 1) for s in range(k + 1)) for f in fs}
survivors = {f for f in range(1 << (2 * k + 2))
             if not any(all((f >> a & 1) == (f >> b & 1) for a, b in t) for t in tests)}
assert survivors == six
print(f"dimension {m}: {1 << (2*k+2)} rules, {len(tests)} pattern pairs, "
      f"every rule except the six has a Garden of Eden")
