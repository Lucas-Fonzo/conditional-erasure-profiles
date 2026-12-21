"""Independent Pauli enumeration for all smaller d=3 entries and the identified triple."""

from audit_cv import parse, span, profile, CODES, Path, json, hashlib, Counter
from reproduce import test
from math import comb

if not __debug__:
    raise RuntimeError()
result = json.loads(Path("cv-results.json").read_text())
for n in range(5, 9):
    data = Path(f"codes_n_{n}_k_1.json").read_bytes()
    assert hashlib.sha256(data).hexdigest() == result["files"][str(n)]["sha256"]
    database = json.loads(data)
    seen = {}
    for i, r in database.items():
        if r["d"] != 3 or n == 8 and int(i) not in (810, 925, 926):
            continue
        gens = parse(r)
        W, H, Q = test(n, " ".join(gens))
        _, w, (hist, *profiles) = profile(span(gens))
        assert tuple(W[t] for t in range(n + 1)) == w
        assert tuple(tuple(H[t, j] for j in range(3)) for t in range(n + 1)) == hist
        assert Q == [Counter(p) for p in profiles]
        seen[int(i)] = (w, hist, *profiles)
    print(n, len(seen))
    if n < 8:
        for x in seen.values():
            for y in seen.values():
                if x[1:3] == y[1:3]:
                    assert x[3:] == y[3:]
        continue
    assert len({x[:3] for x in seen.values()}) == 1
    assert len({tuple(sorted(a + b for _, a, b in x[3])) for x in seen.values()}) == 3
    for name, src in zip("AB", CODES[8]):
        cert = result["matches"][name]
        i = cert["index"]
        assert sorted(cert["destination"]) == list(range(8))
        assert all(p[0] == "I" and set(p) == set("IXZY") for p in cert["images_IXZY"])

        def apply(s):
            row = ["I"] * 8
            for k, c in enumerate(s):
                row[cert["destination"][k]] = cert["images_IXZY"][k]["IXZY".index(c)]
            return "".join(row)

        target = parse(database[str(i)])
        assert target == cert["generators"]
        assert span([apply(s) for s in src.split()]) == span(target)
        print(name, i, "verified")
