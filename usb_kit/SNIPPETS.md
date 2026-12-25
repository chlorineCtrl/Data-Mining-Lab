# Small Snippets — adapt, don't paste blindly

## 1. Optional parameter + validation

```python
def fpgrowth(transactions, min_sup, max_len=None):
    if not (0 < min_sup <= 1):
        raise ValueError("min_sup must be a fraction in (0, 1]")
    ...
```

If `min_sup` may be a count instead of a fraction:

```python
    n = len(transactions)
    min_sup_count = int(min_sup) if min_sup > 1 else math.ceil(min_sup * n)
```

## 2. Percentage formatting

```python
pct = round(support / len(original_data) * 100, 2)
# save original_data = len(transactions) / len(sequences) at the top,
# never use len(active_txns) or len(projected_db)
```

## 3. Post-filter patterns (any algorithm with flat dict `result`)

```python
if max_len is not None:
    result = {p: c for p, c in result.items() if len(p) <= max_len}
if min_len is not None:
    result = {p: c for p, c in result.items() if len(p) >= min_len}
if required_item is not None:
    result = {p: c for p, c in result.items() if required_item in p}
# top-N by support, deterministic:
top = sorted(result.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
```

For Apriori's nested result: filter each level list, then rebuild `itemsets_by_k`,
`total_frequent = sum(len(v) for v in ...)`, `max_k = max(itemsets_by_k, default=0)`.

## 4. Max length — Apriori

```python
while max_len is None or k <= max_len:
    if trie.generate_candidates(k) == 0:
        break
    ...
```

## 5. Max length — FP-Growth (BOTH branches)

```python
def mine_tree(root, header_table, min_sup_count, prefix, frequent_itemsets,
              max_len=None, debug=False):
    if is_single_path(root):
        ...
        limit = len(path_nodes) if max_len is None else max(0, max_len - len(prefix))
        for size in range(1, limit + 1):
            for chosen in combinations(path_nodes, size):
                ...
        return

    for item in items_ascending:
        new_prefix = prefix + (item,)
        if max_len is not None and len(new_prefix) > max_len:
            continue          # also skip recursion for this item
        frequent_itemsets[tuple(sorted(new_prefix))] = entry.support
        cond_patterns = extract_prefix_paths(entry.head)
        if debug:
            print("item", item, "cond_patterns", cond_patterns)
        if not cond_patterns:
            continue
        cond_root, cond_header = build_fptree(cond_patterns, min_sup_count, weighted=True)
        if cond_header:
            mine_tree(cond_root, cond_header, min_sup_count, new_prefix,
                      frequent_itemsets, max_len, debug)
```

Note: `continue` above skips recursion for too-long prefixes; that is safe because
any longer extension would also exceed `max_len`. Keep default `max_len=None` unchanged.

## 6. Max length — GSP

```python
k = 1
while current_level:
    k += 1
    if max_len is not None and k > max_len:
        break
    ...generate/count/prune...
```

(or check `k <= max_len` at the top of the level loop; level 1 already recorded.)

## 7. Max length + debug — PrefixSpan

```python
def prefixspan(sequences, min_sup, max_len=None, debug=False):
    ...
    def mine(database, prefix):
        if debug:
            print("prefix:", prefix, "| db:", database)
        if max_len is not None and len(prefix) >= max_len:
            return
        counts = defaultdict(int)
        for seq in database:
            for item in set(seq):
                counts[item] += 1
        ...
        for item in sorted(frequent_items):
            new_prefix = prefix + (item,)
            result[new_prefix] = counts[item]
            if debug:
                print("  extend", new_prefix, "support", counts[item],
                      "proj_db", projections[item])
            if projections[item]:
                mine(projections[item], new_prefix)
```

## 8. Raw (order-preserving) sequence loader for GSP / PrefixSpan

Replace line 34 in `load_sequences`:

```python
items = tuple(int(x) for x in line.split())
if items:
    sequences.append(items)
```

- Keeps order and duplicates.
- PrefixSpan stays correct (matches brute force on repeated items).
- GSP with repeated adjacent items also needs `generate_candidates` line 58 relaxed:
  currently `if left == right or left[-1] == right[-1]: continue` blocks `(1,1)`.

## 9. Debug candidate output (GSP)

```python
candidates = generate_candidates(current_level, previous_set, k)
if debug:
    print("k", k, "candidates", sorted(candidates))
...
if debug:
    for cand in sorted(candidates):
        print("  ", cand, "->", counts[cand], "count")
```

## 10. Candidate names in Apriori

`generate_candidates(k)` only returns a count. To print names, collect them inside
`generate_candidates` where each candidate is accepted (`left_children[right_item] = ...`),
or walk the trie at depth `k` after generation with `_collect_nodes_at_depth`.
