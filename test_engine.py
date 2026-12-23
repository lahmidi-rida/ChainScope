from engine import *
import unittest


class Tests(unittest.TestCase):
    def setUp(self):
        self.l = Ledger({"a": 100})
        self.l.append(Block("b", "origin", [(1, "a", "b", 80), (2, "b", "c", 40)]))

    def test_path(self):
        self.assertEqual(self.l.path("a", "c"), ["a", "b", "c"])
        self.assertEqual(self.l.path("c", "a"), [])

    def test_reorg(self):
        self.l.replace("origin", [Block("c", "origin", [(1, "a", "c", 10)])])
        self.assertEqual(self.l.balance["a"], 90)
        self.assertNotIn(2, self.l.ids)

    def test_atomic(self):
        with self.assertRaises(ValueError):
            self.l.replace("origin", [Block("x", "origin", [(3, "a", "b", 101)])])
        self.assertEqual(self.l.balance["c"], 40)
        with self.assertRaises(ValueError):
            self.l.append(Block("z", "b", [(1, "a", "b", 10)]))
