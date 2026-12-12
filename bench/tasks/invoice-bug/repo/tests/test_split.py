import unittest

from billing.split import split
from billing.statement import statement


class SplitTest(unittest.TestCase):
    def test_even(self):
        self.assertEqual(split(100, [1, 1]), [50, 50])

    def test_weighted(self):
        self.assertEqual(split(400, [3, 1]), [300, 100])

    def test_statement(self):
        self.assertEqual(statement(300, {"ana": 1, "bo": 1}), ["ana: $1.50", "bo: $1.50"])
