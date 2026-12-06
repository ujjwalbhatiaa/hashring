"""Consistent hash ring with virtual nodes and optional weights.

Pure standard library. Deterministic: the same nodes always give the same ring.
"""
import bisect
import hashlib


def _hash(key):
    return int.from_bytes(hashlib.md5(key.encode("utf-8")).digest()[:8], "big")


class HashRing:
    def __init__(self, nodes=None, vnodes=100):
        if vnodes < 1:
            raise ValueError("vnodes must be at least 1")
        self.vnodes = vnodes
        self._weights = {}
        self._keys = []
        self._ring = {}
        for node in nodes or []:
            self.add(node)

    def __len__(self):
        return len(self._weights)

    def __contains__(self, node):
        return node in self._weights

    def nodes(self):
        return sorted(self._weights)

    def add(self, node, weight=1):
        if weight < 1:
            raise ValueError("weight must be at least 1")
        if node in self._weights:
            raise ValueError("node already on the ring: %s" % node)
        self._weights[node] = weight
        for i in range(self.vnodes * weight):
            h = _hash("%s#%d" % (node, i))
            self._ring[h] = node
            bisect.insort(self._keys, h)

    def remove(self, node):
        if node not in self._weights:
            raise KeyError(node)
        weight = self._weights.pop(node)
        for i in range(self.vnodes * weight):
            h = _hash("%s#%d" % (node, i))
            if self._ring.get(h) == node:
                del self._ring[h]
                idx = bisect.bisect_left(self._keys, h)
                del self._keys[idx]

    def get(self, key):
        if not self._keys:
            raise LookupError("ring is empty")
        idx = bisect.bisect(self._keys, _hash(key)) % len(self._keys)
        return self._ring[self._keys[idx]]

    def get_replicas(self, key, count):
        """Return up to `count` distinct nodes walking clockwise from key."""
        if not self._keys:
            raise LookupError("ring is empty")
        count = min(count, len(self._weights))
        start = bisect.bisect(self._keys, _hash(key))
        found = []
        for step in range(len(self._keys)):
            node = self._ring[self._keys[(start + step) % len(self._keys)]]
            if node not in found:
                found.append(node)
                if len(found) == count:
                    break
        return found

    def distribution(self, keys):
        counts = {n: 0 for n in self._weights}
        for k in keys:
            counts[self.get(k)] += 1
        return counts


def main(argv=None):
    import argparse
    p = argparse.ArgumentParser(description="Map keys to nodes on a consistent hash ring.")
    p.add_argument("--nodes", required=True, help="comma separated node names")
    p.add_argument("--vnodes", type=int, default=100)
    p.add_argument("--replicas", type=int, default=1)
    p.add_argument("keys", nargs="+")
    a = p.parse_args(argv)
    ring = HashRing([n for n in a.nodes.split(",") if n], vnodes=a.vnodes)
    for k in a.keys:
        print("%s -> %s" % (k, ",".join(ring.get_replicas(k, a.replicas))))


if __name__ == "__main__":
    main()
