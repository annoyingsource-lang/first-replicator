"""Hidden Markov processes and their forward / reverse epsilon-machines.

A process is given by labelled transition matrices T[x][i, j] =
P(emit x, go to j | in i).  From them we compute, exactly (up to float
tolerance), for the process read forwards and read backwards:

  * the epsilon-machine (minimal optimal predictor) via the mixed-state
    construction followed by merging of predictively equivalent states,
  * its number of recurrent states N and statistical complexity C
    (Shannon entropy, in bits, of the stationary distribution over them),
  * the entropy rate h (bits/symbol; the same in both directions).

Causal irreversibility (Crutchfield, Ellison, Mahoney 2009) is
Xi = C_forward - C_reverse.
"""
import json
import numpy as np

TOL = 1e-9          # two probabilities closer than this are "equal"
CAP = 400           # give up on a machine with more mixed states than this


def stationary(T):
    """Stationary distribution of the hidden chain sum_x T[x]."""
    M = T.sum(0)
    w, v = np.linalg.eig(M.T)
    p = np.real(v[:, np.argmax(np.real(w))])
    p = np.abs(p)
    return p / p.sum()


def reverse(T):
    """Generator of the time-reversed process: T~_x = D^-1 T_x^T D."""
    pi = stationary(T)
    return np.array([(Tx.T * pi[None, :]) / pi[:, None] for Tx in T])


def strongly_connected(T):
    M = (T.sum(0) > 0).astype(int)
    n = len(M)
    R = np.linalg.matrix_power(M + np.eye(n, dtype=int), n) > 0
    return bool(R.all())


def mixed_states(T, cap=CAP):
    """Breadth-first enumeration of mixed (belief) states from the stationary
    start.  Returns (states, trans) with trans[s][x] = (prob, successor) or
    None if more than `cap` states are needed (machine treated as infinite)."""
    k = T.shape[0]
    start = stationary(T)
    key = lambda mu: tuple(np.round(mu, 8))
    index = {key(start): 0}
    states = [start]
    trans = []
    i = 0
    while i < len(states):
        mu = states[i]
        row = {}
        for x in range(k):
            v = mu @ T[x]
            p = v.sum()
            if p > 1e-12:
                nu = v / p
                kk = key(nu)
                if kk not in index:
                    if len(states) >= cap:
                        return None
                    index[kk] = len(states)
                    states.append(nu)
                row[x] = (p, index[kk])
        trans.append(row)
        i += 1
    return states, trans


def recurrent_and_minimise(trans, k):
    """Keep the recurrent class of the mixed-state machine, then merge states
    with identical future behaviour (partition refinement).  Returns
    (N, C_bits, h_bits)."""
    n = len(trans)
    P = np.zeros((n, n))
    for s, row in enumerate(trans):
        for x, (p, t) in row.items():
            P[s, t] += p
    # stationary distribution over mixed states by power iteration from start
    d = np.zeros(n); d[0] = 1.0
    avg = np.zeros(n)
    for it in range(20000):
        d = d @ P
        if it >= 10000:
            avg += d
    avg /= avg.sum()
    rec = [s for s in range(n) if avg[s] > 1e-7]
    # partition refinement on recurrent states
    block = {s: 0 for s in rec}
    while True:
        sig = {}
        for s in rec:
            sg = tuple((x, round(trans[s][x][0], 6), block[trans[s][x][1]])
                       if x in trans[s] and trans[s][x][1] in block else (x, 0.0, -1)
                       for x in range(k))
            sig[s] = sg
        ids = {}
        new = {s: ids.setdefault(sig[s], len(ids)) for s in rec}
        if len(ids) == len(set(block.values())):
            block = new
            break
        block = new
    nb = len(set(block.values()))
    w = np.zeros(nb)
    for s in rec:
        w[block[s]] += avg[s]
    w = w / w.sum()
    C = float(-(w[w > 0] * np.log2(w[w > 0])).sum())
    # entropy rate from the (unifilar) mixed-state machine
    h = 0.0
    for s in rec:
        for x, (p, t) in trans[s].items():
            h -= avg[s] * p * np.log2(p)
    h /= avg[rec].sum()
    return nb, C, float(h)


def analyse(T):
    """Return dict with N, C for both directions (None if above CAP) and h."""
    out = {}
    for name, G in (("fwd", T), ("rev", reverse(T))):
        ms = mixed_states(G)
        if ms is None:
            out[name] = None
        else:
            N, C, h = recurrent_and_minimise(ms[1], T.shape[0])
            out[name] = {"N": N, "C": C, "h": h}
    return out


def random_unifilar(rng, n, k, p_edge):
    """Random unifilar machine: in each state each symbol is present with
    probability p_edge, with a Dirichlet weight and a random successor."""
    T = np.zeros((k, n, n))
    for i in range(n):
        present = rng.random(k) < p_edge
        if not present.any():
            present[rng.integers(k)] = True
        w = rng.dirichlet(np.ones(present.sum()) * 2.0)
        for x, wx in zip(np.flatnonzero(present), w):
            T[x, i, rng.integers(n)] = wx
    return T


def sample(T, rng, batch, length):
    """Sample `batch` sequences of `length` symbols from the stationary process.
    Vectorised over the batch."""
    k, n, _ = T.shape
    pi = stationary(T)
    flat = T.transpose(1, 0, 2).reshape(n, k * n)      # state -> (symbol, next)
    cum = np.cumsum(flat, axis=1)
    cum[:, -1] = 1.0
    s = rng.choice(n, size=batch, p=pi)
    out = np.empty((batch, length), dtype=np.int64)
    for t in range(length):
        u = rng.random(batch)
        idx = (u[:, None] > cum[s]).sum(1)
        out[:, t] = idx // n
        s = idx % n
    return out


def bayes_predictions(T, seqs):
    """Exact optimal next-symbol distributions.  out[b, t, x] =
    P(x_t = x | x_0..x_{t-1}) for the stationary process generated by T."""
    k, n, _ = T.shape
    B, L = seqs.shape
    mu = np.tile(stationary(T), (B, 1))
    out = np.empty((B, L, k))
    Tsum = T.sum(2)                                     # [x, i] = P(x | state i)
    for t in range(L):
        out[:, t, :] = mu @ Tsum.T
        v = np.einsum("bi,bij->bj", mu, T[seqs[:, t]])
        mu = v / v.sum(1, keepdims=True)
    return out


def save(T):
    return T.tolist()


def load(obj):
    return np.array(obj)


if __name__ == "__main__":
    # self-test on processes with known answers
    # Even process: 2 states, C = H(2/3) = 0.9183, h = 2/3; reversible.
    p = 0.5
    even = np.zeros((2, 2, 2)); even[0, 0, 0] = p; even[1, 0, 1] = 1 - p; even[1, 1, 0] = 1
    print("even", analyse(even))
    # Golden mean: C = 0.9183, h = 2/3, reversible
    gm = np.zeros((2, 2, 2)); gm[1, 0, 0] = .5; gm[0, 0, 1] = .5; gm[1, 1, 0] = 1
    print("golden", analyse(gm))
    # Random Insertion Process (Crutchfield, Ellison, Mahoney 2009, p = q = 1/2):
    # published values C+ = 1.5219 (3 states), C- = 1.8464 (4 states), h = 3/5.
    rip = np.zeros((2, 3, 3)); pp = qq = .5
    rip[0, 0, 1] = pp; rip[1, 0, 2] = 1 - pp      # A: random bit; 0 -> B, 1 -> C
    rip[0, 1, 2] = qq; rip[1, 1, 2] = 1 - qq      # B: second random bit -> C
    rip[1, 2, 0] = 1                              # C: emit 1 -> A
    print("rip", analyse(rip))
