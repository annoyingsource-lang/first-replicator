"""Check, with nothing but the Python standard library, that exactly six
outer-totalistic two-state rules are surjective on the von Neumann, hexagonal
and Moore ("Life-like") neighbourhoods.

certificates.json holds pairs of patterns (x, y). Outside its rectangle each
pattern is extended by dead cells, so x and y differ in finitely many cells.
If a rule sends x and y to the same configuration, Moore's theorem says the
rule has a Garden of Eden. A rule is its table f(c, s): c = own state,
s = number of live neighbours.   Run: python3 verify_certificates.py
"""
import json, os

HOODS = {
    "von Neumann": [(0, 1), (1, 0), (0, -1), (-1, 0)],
    "hexagonal": [(0, 1), (1, 0), (0, -1), (-1, 0), (1, -1), (-1, 1)],
    "Moore": [(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1) if (a, b) != (0, 0)],
}

def required_equalities(x, y, hood):
    """Table entries that must agree for x and y to have the same image."""
    assert x != y and len(x) == len(y) and all(len(r) == len(x[0]) for r in x + y)
    live = [{(i, j) for i, r in enumerate(p) for j, ch in enumerate(r) if ch == "O"} for p in (x, y)]
    k = len(hood)
    need = set()
    # One extra ring: beyond it no cell can see any part of either pattern.
    for i in range(-1, len(x) + 1):
        for j in range(-1, len(x[0]) + 1):
            entry = []
            for p in live:
                s = sum((i + a, j + b) in p for a, b in hood)
                entry.append(((i, j) in p) * (k + 1) + s)   # bit index of f(c, s)
            if entry[0] != entry[1]:
                need.add((min(entry), max(entry)))
    return sorted(need)

def six(k):
    """identity, complement, and the four rules  s + (0, 1, c or 1+c)  mod 2"""
    fs = [lambda c, s: c, lambda c, s: 1 - c, lambda c, s: s % 2, lambda c, s: (s + 1) % 2,
          lambda c, s: (s + c) % 2, lambda c, s: (s + c + 1) % 2]
    return {sum(f(c, s) << (c * (k + 1) + s) for c in (0, 1) for s in range(k + 1)) for f in fs}

here = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(here, "certificates.json")))
for name, hood in HOODS.items():
    k = len(hood)
    tests = [required_equalities(x, y, hood) for x, y in data[name]]
    survivors = {f for f in range(1 << (2 * k + 2))
                 if not any(all((f >> a & 1) == (f >> b & 1) for a, b in t) for t in tests)}
    assert survivors == six(k), name
    print(f"{name}: {1 << (2*k+2)} rules, {len(tests)} pattern pairs, every rule except the 6 listed has a Garden of Eden")
