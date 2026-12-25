# Expected outputs for the sanity datasets

Run everything with `min_sup` = **fraction** unless stated otherwise.
Threshold count = `ceil(min_sup * number_of_lines)`.

## Default loaders

All base files currently load a line with
`sorted(set(int(x) for x in line.split()))` — **order is lost and duplicates are removed per line**.

### `toy_transactions_5.dat` (5 transactions)

Apriori `apriori_trie(txns, 0.4)`:

```
itemsets_by_k = {
  1: [((1,), 3), ((2,), 4), ((3,), 2), ((4,), 2)],
  2: [((1, 2), 2), ((2, 4), 2)],
}
total_frequent = 6, max_k = 2, min_sup_count = 2
```

FP-Growth `fpgrowth(txns, 0.4)`:

```
{(1,): 3, (1, 2): 2, (2,): 4, (2, 4): 2, (3,): 2, (4,): 2}
```

### `toy_transactions_9.dat` (9 transactions, `min_sup = 2/9`)

| Algorithm | Result |
|---|---|
| Apriori | 13 itemsets, `max_k = 3`, level 3 = `(1,2,3):2`, `(1,2,5):2` |
| FP-Growth | 13 itemsets; level-3 entries `{(1,2,3): 2, (1,2,5): 2}` |

### `toy_sequences_5.dat` (5 sequences, `min_sup = 0.4`)

GSP and PrefixSpan both return:

```
{(1,): 3, (1, 2): 2, (2,): 4, (2, 4): 2, (3,): 2, (4,): 2}
```

---

## Raw-loader datasets (after changing `load_sequences`)

To preserve order/repeats, replace the loaders' `sorted(set(...))` with:

```python
items = tuple(int(x) for x in line.split())
if items:
    sequences.append(items)
```

### `toy_sequences_order_raw.dat` (5 sequences, genuinely order-sensitive)

Raw sequences: `(1,2,3), (2,1,3), (1,3,2), (1,2,3), (3,2,1)`.

`min_sup = 0.4` → 9 patterns (same for GSP and PrefixSpan, equals brute force):

```
{(1,):5, (1,2):3, (1,2,3):2, (1,3):4, (2,):5, (2,1):2, (2,3):3, (3,):5, (3,2):2}
```

`min_sup = 0.6` → 6 patterns:

```
{(1,):5, (1,2):3, (1,3):4, (2,):5, (2,3):3, (3,):5}
```

With the **default loader** every line becomes `(1,2,3)` → GSP gives
`{(1,):5, (1,2):5, (1,2,3):5, (1,3):5, (2,):5, (2,3):5, (3,):5}` at both thresholds.
Use this to prove the loader matters.

### `toy_sequences_repeats_raw.dat` (5 sequences with repeated items)

Raw sequences: `(1,1,2), (1,2,2), (2,1,1), (1,2), (2,1)`.

Brute-force frequent subsequences (`min_sup = 0.4`, min count 2):

```
{(1,):5, (1,1):2, (1,2):3, (2,):5, (2,1):2}
```

- **PrefixSpan** (raw loader) matches brute force exactly at 0.4 and 0.6.
- **GSP** (raw loader) at 0.4 returns `{(1,):5, (1,2):3, (2,):5, (2,1):2}` — it misses `(1,1)`
  because `generate_candidates` skips `left[-1] == right[-1]`. Fixing that is the G8 hook
  in `LIKELY_MODIFICATION_HOOKS.md`. At 0.6 both match brute force
  `{(1,):5, (1,2):3, (2,):5}`.
