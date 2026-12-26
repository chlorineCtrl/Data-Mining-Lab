# One-Page Cheatsheet (CSE 906 Midterm 2 — Lab)

Full hook tables: `LIKELY_MODIFICATION_HOOKS.md`.

## Common interface

| File | Entry point | Input | Output | Threshold |
|---|---|---|---|---|
| `apriori.py` | `apriori_trie(transactions, min_sup)` | list of sorted unique int tuples | `{"itemsets_by_k": {k: [((items...), support), ...]}, "total_frequent", "max_k", "min_sup_count"}` | `ceil(min_sup * len(transactions))` |
| `fpgrowth.py` | `fpgrowth(transactions, min_sup)` | same | flat `{sorted_itemset_tuple: support}` | same |
| `gsp.py` | `gsp(sequences, min_sup)` | list of int tuples (sequences) | flat `{sequence_tuple: support}` | same |
| `prefixspan.py` | `prefixspan(sequences, min_sup)` | same | flat `{sequence_tuple: support}` | same |

- `min_sup` is a **fraction** in all four. Denominator for support % is always the **original** `len(data)`.
- Itemsets (Apriori, FP-Growth): item order irrelevant → loader does `tuple(sorted(set(...)))`.
- Sequences (GSP, PrefixSpan): order matters → but loader ALSO sorts+sets per line (trap!).
- Do **not** run the `00_base/` files directly (`__main__` runs benchmarks needing `datasets/`).
  The `03_exam_copies/` files ARE safe to run directly (simple editable `__main__`), or use `quickcheck.py` / import.

## Apriori — `apriori_trie` lines 208–240

- `build_level_1` (36–52): count items, keep `>= min_sup_count`, insert as root children.
- `filter_transactions` (198–205): keep frequent 1-items, drop txns `< 2` items (for speed).
- Loop k=2..: `generate_candidates(k)` (73–105, returns count) → `count_support_single_scan(active_txns, k)` (107–135) → `prune_trie(k, min_sup_count)` (137–158, returns survivors) → `collect_frequent_itemsets(k)` (160–174).
- Trap: subset loop `range(len(prefix))` checks only prefix-drop subsets — correct by construction.
- Max length: stop loop `while k <= max_len`. Min length / item filter: post-filter `itemsets_by_k`, recompute `total_frequent`, `max_k`.

## FP-Growth — `fpgrowth` lines 196–208

- `build_fptree(patterns, min_sup_count, weighted=False)` (87–129): 2 passes, sort items by descending support (tie: item asc), header table links.
- `mine_tree(root, header_table, min_sup_count, prefix, frequent)` (161–193):
  - **Branch 1 (164–176): single path** → all `combinations`, support = min node count.
  - **Branch 2 (178–193):** items ascending support → record `new_prefix`, `cond_patterns = extract_prefix_paths(entry.head)` (140–158), build weighted conditional tree, recurse.
- **Trap:** max length / debug changes must cover **both branches**. Record only `len(new_prefix) <= max_len`; recurse only if `< max_len`.
- Keys stored `tuple(sorted(...))`; recursion `prefix` is extension order. Return is flat — compute `max_k` yourself.

## GSP — `gsp` lines 119–161

- Level 1: each item once per sequence (`set(seq)`), keep `>= min_count`.
- Loop: `generate_candidates` (44–74) join by `seq[:-1]`, candidate `left + (right[-1],)`, prune if any `(k-1)`-subsequence missing; `count_support_single_scan` (77–113) trie + DFS subsequence match, `matched` set = count once per sequence.
- Max length: `while current_level and k <= max_len`.
- Trap: `load_sequences` line 34 sorts+dedups (destroys order & repeats). For order-sensitive data replace with `tuple(int(x) for x in line.split())`. Repeated adjacent items like `(1,1)` need `generate_candidates` line 58 relaxed.

## PrefixSpan — `prefixspan` lines 44–93

- `mine(database, prefix)`: count items once per projected sequence; frequent items; build `projections[item]` = suffixes after first occurrence (`used` set); record `prefix + (item,)` with count; recurse if projections non-empty.
- Max length: at start of `mine`, `if len(prefix) >= max_len: return` (param passed from entry).
- Debug: print `prefix`, `item`, `projections[item]`; wrap in `debug=False` flag.
- Trap: support % must divide by original `len(sequences)`, not projected DB length.
- Raw loader fix preserves order/repeats; PrefixSpan already matches brute force on repeats.

## 5-step edit recipe

1. Add optional parameter with default (`max_len=None`, `debug=False`) at entry point.
2. Change only the loop/recursion recording condition first.
3. Verify old call still gives base output; then test new behaviour.
4. Recompute derived fields after filtering.
5. Run `quickcheck.py` (adjust only if the question intentionally changes the return shape).
