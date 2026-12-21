"""Reproduce the small examples with plain Python 3.10+. No dependencies or data files."""

from collections import Counter
from itertools import combinations
from math import comb

CODES = {
    8: [
        "XIIIIIZZ IXIZIIZI IZIXZZIZ IIXZXZZI IIZZIXZZ ZZXIZIXZ ZIYZZIIY",
        "XIIIZIIZ IXIIZIZI IIZXIZIZ ZZIIXZII IIIZZXZZ IZXZIZXI ZIYIIZZY",
    ],
    10: [
        "IXIIXIIXXI IIXIIXIXXI IIIXIIXXXI XXXXIIIXIX ZIIIIIIIIZ IZZIZZIIII IZIZZIZIII IIIIZZZZIZ IZIIIZZIZZ",
        "XIIIIIXIIX IXIIIIIXIX IIXIXIXXIX IIIXIXXXIX IIXXIIXXXX IIZZZZIIII ZIIIZZZIZI IZIIZZIZZI ZZZIIZIIIZ",
    ],
}


def test(n, code):
    full = (1 << n) - 1

    def support(v):
        return (v | v >> n) & full

    def swap(v):
        return ((v & full) << n) | (v >> n)

    gens = []
    for row in code.split():
        assert len(row) == n
        gens.append(
            sum(
                (int(c in "XY") + (int(c in "ZY") << n)) << i for i, c in enumerate(row)
            )
        )
    S = {0}
    for g in gens:
        S |= {s ^ g for s in S}
    assert len(S) == 1 << (n - 1)
    # Count every commuting Pauli and every stabilizer by exact support, ignoring phases.
    normal = [0] * (1 << n)
    stab = normal.copy()
    checks = list(map(swap, gens))

    def commutes(v):
        return all((v & h).bit_count() % 2 == 0 for h in checks)

    for v in S:
        assert commutes(v)
        stab[support(v)] += 1
    for v in range(1 << (2 * n)):
        if commutes(v):
            normal[support(v)] += 1
    assert sum(normal) == 1 << (n + 1)
    weights = Counter(support(v).bit_count() for v in S)
    for i in range(n):
        for m in range(1 << n):
            if m >> i & 1:
                for a in (normal, stab):
                    a[m] += a[m ^ (1 << i)]
    dims = []
    for a, b in zip(normal, stab):
        assert a in (b, 2 * b, 4 * b)
        dims.append((a // b).bit_length() - 1)
    assert min(m.bit_count() for m, j in enumerate(dims) if j) == 3
    hist = Counter((m.bit_count(), j) for m, j in enumerate(dims))
    profiles = []
    for b in (1, 2, 3):
        profiles.append(Counter())
        for e in range(1 << n):
            if e.bit_count() != b or dims[e]:
                continue
            h = Counter(
                dims[e | 1 << i | 1 << j]
                for i, j in combinations([i for i in range(n) if not e >> i & 1], 2)
            )
            profiles[-1][(h[0], h[1], h[2])] += 1
    return weights, hist, profiles


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    for n, codes in CODES.items():
        (x, h, p), (y, g, q) = [test(n, c) for c in codes]
        assert h == g and p[0] == q[0] and (x == y) == (n == 8)
        print(
            n,
            "equal stabilizer weights:",
            x == y,
            "equal global and single profiles:",
            True,
        )
        for b in (1, 2, 3):

            def risks(profile):
                r = Counter()
                for (_, i, j), freq in profile[b - 1].items():
                    r[i + j] += freq
                return sorted(r.items())

            print(b, comb(n - b, 2), risks(p), risks(q))
            if b == 2 or (b == 3 and n == 10):
                assert risks(p) != risks(q)
