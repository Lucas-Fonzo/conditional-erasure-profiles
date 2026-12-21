"""Regression tests for Tables 1 and 2 and the worked example. No downloads."""

import unittest
from collections import Counter
from itertools import combinations
from audit_cv import span, profile
from reproduce import test as enumerate_paulis

ROWS = {
    810: "XIIIIIZZ XIIXZIII IXXIZIZI IZZIIXIZ ZZIZIIXI YIIYIZIX ZIYIXIIY",
    925: "XIIIIIZZ IXIIIZZI XIXXIZII IIZYYIZI IZIZXXII ZIYIXIIY IZXIIIXX",
    926: "IXIIIZZI IIXIZZII IIIXZIZZ IZZIIXIZ ZIIIXXXI ZIXZIIIX XIZZXIZI",
}
RISK = {
    810: [0, 2, 4, 1, 6, 5, 8, 2],
    925: [2, 0, 3, 2, 3, 10, 6, 2],
    926: [2, 0, 3, 2, 2, 12, 5, 2],
}


class ErasureTests(unittest.TestCase):
    def test_reported_tables(self):
        for i, row in ROWS.items():
            with self.subTest(index=i):
                d, w, (g, h1, h2, h3) = profile(span(row.split()))
                self.assertEqual(d, 3)
                self.assertEqual(w, (1, 0, 0, 2, 8, 28, 44, 34, 11))
                self.assertEqual(
                    g,
                    (
                        (1, 0, 0),
                        (8, 0, 0),
                        (28, 0, 0),
                        (46, 10, 0),
                        (12, 46, 12),
                        (0, 10, 46),
                        (0, 0, 28),
                        (0, 0, 8),
                        (0, 0, 1),
                    ),
                )
                self.assertEqual(
                    h1, tuple(sorted((21 - t, t, 0) for t in [1, 2, 2, 4, 4, 5, 5, 7]))
                )
                risk = Counter(a + b for _, a, b in h2)
                self.assertEqual(risk, Counter(dict(enumerate(RISK[i], 8))))
                self.assertEqual(sum(k * v for k, v in risk.items()), 348)
                self.assertEqual(
                    [Counter(p) for p in (h1, h2, h3)], enumerate_paulis(8, row)[2]
                )

    def test_page_one(self):
        group = span(ROWS[926].split())

        def count(e):
            return sum(all(not v[i] for i in range(8) if i not in e) for v in group)

        safe = set()
        for pair in combinations([0, 2, 3, 4, 6, 7], 2):
            erased = {1, 5, *pair}
            if count(erased) == 2 * count(set(range(8)) - erased):
                safe.add(pair)
        self.assertEqual(safe, {(0, 6), (2, 3), (2, 4), (2, 6), (2, 7), (3, 6), (6, 7)})
