"""Run after fetch_cv.py, from this directory. Python 3.10+, standard library."""

import json, math, re, hashlib
from collections import Counter, defaultdict
from itertools import permutations, combinations
from pathlib import Path
from reproduce import CODES
from fetch_cv import rev

P = "IXZY"


def parse(row):
    result = []
    for g in row["isotropic_generators"]:
        a = ["I"] * row["n"]
        assert re.fullmatch("(?:[XYZ][0-7])+", g)
        for c, i in re.findall("([XYZ])([0-7])", g):
            assert a[int(i)] == "I"
            a[int(i)] = c
        result.append("".join(a))
    return result


def span(gens):
    n = len(gens[0])
    S = {(0,) * n}
    for g in gens:
        v = tuple(map(P.index, g))
        assert len(v) == n and all(
            sum(bool(x and y and x != y) for x, y in zip(v, s)) % 2 == 0 for s in S
        )
        S.update({tuple(x ^ y for x, y in zip(v, s)) for s in S})
    assert len(S) == 1 << (n - 1)
    return S


def profile(S):
    n = len(next(iter(S)))
    N = 1 << n
    support = [0] * N
    for s in S:
        support[sum(1 << i for i, x in enumerate(s) if x)] += 1
    weights = tuple(
        sum(v for m, v in enumerate(support) if m.bit_count() == w)
        for w in range(n + 1)
    )
    for i in range(n):
        for m in range(N):
            if m >> i & 1:
                support[m] += support[m ^ (1 << i)]
    assert all(t.bit_count() == 1 for t in support)
    j = [
        2 * m.bit_count()
        - (n - 1)
        + support[N - 1 - m].bit_length()
        - support[m].bit_length()
        for m in range(N)
    ]
    assert all(x in (0, 1, 2) for x in j)
    d = min(m.bit_count() for m in range(N) if j[m])
    if d != 3:
        return d, weights, None
    hist = tuple(
        tuple(sum(m.bit_count() == w and j[m] == r for m in range(N)) for r in range(3))
        for w in range(n + 1)
    )

    def prof(b):
        out = []
        for m in range(N):
            if m.bit_count() != b or j[m]:
                continue
            h = Counter(
                j[m | 1 << i | 1 << k]
                for i, k in combinations([i for i in range(n) if not m >> i & 1], 2)
            )
            out.append(tuple(h[r] for r in range(3)))
        return tuple(sorted(out))

    return d, weights, (hist, prof(1), prof(2), prof(3))


def witness(S, T):
    def fingerprint(U, i):
        return Counter(v.count(0) for v in U if v[i])

    def visit(perm, local):
        i = len(perm)
        if i == 8:
            mapped = {
                tuple(local[perm.index(k)][v[perm.index(k)]] for k in range(8))
                for v in S
            }
            assert mapped == T
            return dict(
                destination=perm, images_IXZY=["".join(P[x] for x in p) for p in local]
            )
        for k in range(8):
            if k in perm or fingerprint(S, i) != fingerprint(T, k):
                continue
            dst = perm + [k]
            target = {tuple(v[t] for t in dst) for v in T}
            for p in permutations((1, 2, 3)):
                maps = local + [(0,) + p]
                if {tuple(f[v[t]] for t, f in enumerate(maps)) for v in S} == target:
                    r = visit(dst, maps)
                    if r:
                        return r

    return visit([], [])


def main():
    if not __debug__:
        raise RuntimeError()
    src = [span(g.split()) for g in CODES[8]]
    profiles = [profile(A) for A in src]
    summary = dict(revision=rev, files={}, matches={})
    for n in range(5, 9):
        path = Path(f"codes_n_{n}_k_1.json")
        rows = json.loads(path.read_bytes())
        mass = 0
        groups = defaultdict(list)
        for key, r in rows.items():
            assert r["n"] == n and r["k"] == 1 and int(key) == r["index"]
            size, rem = divmod(6**n * math.factorial(n), r["aut_group_size"])
            assert not rem
            mass += size
            S = span(parse(r))
            d, w, h = profile(S)
            assert d == r["d"] and list(w) == r["weight_enumerator"], key
            if d != 3:
                continue
            groups[h[:2]].append((int(key), h[2:]))
            if n == 8:
                for name, A in zip("AB", src):
                    if profiles["AB".index(name)] != (d, w, h):
                        continue
                    cert = witness(A, S)
                    if cert:
                        assert name not in summary["matches"]
                        summary["matches"][name] = dict(
                            index=int(key), uuid=r["uuid"], generators=parse(r), **cert
                        )
        assert mass * math.prod(2**i - 1 for i in range(1, n)) == math.prod(
            4**i - 1 for i in range(2, n + 1)
        )
        ties = [[i for i, _ in g] for g in groups.values() if len(g) > 1]
        splits = [
            [i for i, _ in g] for g in groups.values() if len({p for _, p in g}) > 1
        ]
        if n < 8:
            assert not splits
        report = dict(
            classes=len(rows),
            d3=sum(map(len, groups.values())),
            groups=len(groups),
            ties=ties,
            splits=splits,
            mass=mass,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        )
        summary["files"][n] = report
        print(n, str(report)[:240])
    assert len(summary["matches"]) == 2
    print(summary["matches"])
    Path("cv-results.json").write_bytes(json.dumps(summary, indent=2).encode())


if __name__ == "__main__":
    main()
