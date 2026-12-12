import random
import unittest
from fractions import Fraction

from billing.split import split
from billing.statement import statement


class Hidden(unittest.TestCase):
    def test_sums_and_fairness(self):
        rng = random.Random(1)
        for _ in range(3000):
            total, ws = rng.randint(-5000, 5000), [rng.randint(0, 9) for _ in range(rng.randint(1, 7))]
            if not sum(ws):
                continue
            got = split(total, ws)
            self.assertEqual(sum(got), total, (total, ws))
            for g, x in zip(got, ws):
                self.assertLess(abs(g - Fraction(total * x, sum(ws))), 1)
                if not x:
                    self.assertEqual(g, 0)

    def test_largest_remainder_and_ties(self):
        self.assertEqual(split(100, [1, 1, 1]), [34, 33, 33])
        self.assertEqual(split(101, [1, 1]), [51, 50])
        self.assertEqual(split(10, [3, 3, 1]), [4, 4, 2])

    def test_refund_mirrors_charge(self):
        for ws in ([1, 1, 1], [3, 3, 1], [0, 2, 5]):
            for t in (1, 2, 99, 100, 101):
                self.assertEqual(split(-t, ws), [-x for x in split(t, ws)])

    def test_huge_amounts_are_exact(self):
        self.assertEqual(sum(split(10**18 + 1, [1, 2, 4])), 10**18 + 1)
        self.assertEqual(split(10**18 + 1, [1, 1]), [5 * 10**17 + 1, 5 * 10**17])

    def test_errors(self):
        for ws in ([], [0, 0], [2, -1], [-1, -1]):
            self.assertRaises(ValueError, split, 100, ws)

    def test_refund_statement(self):
        got = [line.replace("$-", "-$") for line in statement(-300, {"ana": 1, "bo": 1})]
        self.assertEqual(got, ["ana: -$1.50", "bo: -$1.50"])
