# hashring

A consistent hash ring in pure Python (standard library only). Virtual nodes, per-node weights, replica lookup and a small CLI.

When you add or remove a node, only the keys that belonged to that node move. That is the property that makes this useful for caches and sharded stores.

## Use

```python
from hashring import HashRing

ring = HashRing(["cache-a", "cache-b", "cache-c"], vnodes=100)
ring.get("user:42")                 # one node
ring.get_replicas("user:42", 2)     # two distinct nodes, clockwise
ring.add("cache-d", weight=2)       # gets about twice the share
ring.remove("cache-a")
```

CLI:

```
python hashring.py --nodes a,b,c --replicas 2 user:1 user:2
```

## Test

```
python -m unittest discover -s tests
```

## Notes

- Positions come from the first 8 bytes of MD5, so results are stable across runs and machines.
- `add` and `remove` keep a sorted list of positions with `bisect`. Lookups are O(log n).
