import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from hashring import HashRing


class HashRingTests(unittest.TestCase):
    def test_empty_ring_raises(self):
        with self.assertRaises(LookupError):
            HashRing().get("a")

    def test_deterministic(self):
        a = HashRing(["n1", "n2", "n3"])
        b = HashRing(["n3", "n1", "n2"])
        for k in ("x", "y", "z", "user:42"):
            self.assertEqual(a.get(k), b.get(k))

    def test_duplicate_add_rejected(self):
        r = HashRing(["n1"])
        with self.assertRaises(ValueError):
            r.add("n1")

    def test_remove_only_moves_removed_nodes_keys(self):
        r = HashRing(["n1", "n2", "n3", "n4"])
        keys = ["k%d" % i for i in range(2000)]
        before = {k: r.get(k) for k in keys}
        r.remove("n3")
        for k in keys:
            if before[k] != "n3":
                self.assertEqual(r.get(k), before[k])
            else:
                self.assertNotEqual(r.get(k), "n3")

    def test_balance_is_reasonable(self):
        r = HashRing(["a", "b", "c", "d"], vnodes=200)
        dist = r.distribution(["k%d" % i for i in range(8000)])
        for n, c in dist.items():
            self.assertGreater(c, 1000, n)
            self.assertLess(c, 3000, n)

    def test_weight_shifts_load(self):
        r = HashRing(vnodes=100)
        r.add("small", 1)
        r.add("big", 3)
        dist = r.distribution(["k%d" % i for i in range(8000)])
        self.assertGreater(dist["big"], dist["small"] * 2)

    def test_replicas_distinct(self):
        r = HashRing(["a", "b", "c"])
        reps = r.get_replicas("key", 3)
        self.assertEqual(sorted(reps), ["a", "b", "c"])
        self.assertEqual(reps[0], r.get("key"))
        self.assertEqual(len(r.get_replicas("key", 10)), 3)

    def test_remove_missing(self):
        with self.assertRaises(KeyError):
            HashRing(["a"]).remove("b")


if __name__ == "__main__":
    unittest.main()
