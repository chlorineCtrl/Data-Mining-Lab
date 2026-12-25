# Likely Exam Modification Hooks — CSE 906 Midterm 2

Based on the four actual implementations in this workspace (`apriori.py`, `fpgrowth.py`, `gsp.py`, `prefixspan.py`).
Line numbers refer to the current original files (they shift as you edit).

Legend: **H** = very likely exam ask, **M** = plausible, **L** = harder / edge-focused.

---

## 0. Cross-cutting hooks (apply to all 4 algorithms)

| # | Likely ask (phrasing) | Where to hook | Traps / how to test |
|---|---|---|---|
| C1 **H** | "Add an optional parameter to limit the maximum pattern/itemset/sequence length." | Entry point (`apriori_trie`, `fpgrowth`, `gsp`, `prefixspan`) + mining loop/recursion | Default must preserve original output. Limit must apply to **recorded patterns** and to **further extension**. Test `max_len=1`, `max_len=2`, `max_len=None`. |
| C2 **M** | "Only report frequent patterns of length at least `L`." | Final output stage only | Do **not** stop mining at `L`; longer patterns need shorter intermediate patterns. Recompute `total_frequent` / `max_k`. |
| C3 **H** | "Only return patterns containing (or not containing) a given item `x`." | Final output stage (dict/list comprehension) | Denominator and supports unchanged. `max_k`/`total_frequent` must reflect filtered set. Test item that appears in no frequent pattern. |
| C4 **H** | "Show support both as a count and as a percentage." | Output stage / printing | Percentage denominator = **original** number of transactions/sequences, not filtered/active/projected DB. `count / len(data) * 100`. |
| C5 **H** | "Sort output by support descending, or return only the top-N patterns." | Output stage after mining finishes | Sort must be deterministic (tie-break by pattern). Never skip support counting or pruning. |
| C6 **M** | "Treat `min_sup` as a count (or percentage 0–100) instead of a fraction; validate it." | First lines of entry point, before `math.ceil(min_sup * N)` | Validate `0 < min_sup <= 1` (or corresponding range); reject invalid values with a clear error. If it's a count, don't multiply/ceil. Existing convention is `ceil(fraction * N)`. |
| C7 **M** | "Print intermediate algorithm state for debugging (candidates, conditional patterns, projected DB, prefix)." | Inside the relevant loop/recursion | Add `debug=False` default parameter so final output stays clean when off. |
| C8 **M** | "Return extra statistics (number of patterns per length, max length, average length)." | After mining, wrap results | Apriori already returns `max_k`/`total_frequent`; FP/GSP/PrefixSpan return flat `{tuple: support}` so compute from keys. |
| C9 **M** | "Handle empty input, empty transactions, duplicate items, or order correctly." | Entry normalisation / loader | Apriori/FP-Growth: itemsets, order irrelevant → normalise to `tuple(sorted(set(txn)))`; count empty/short txns in denominator? Be explicit. GSP/PrefixSpan: order **matters** — see G7/P7. |
| C10 **L** | "Exclude itemsets/sequences that contain a forbidden item, or restrict to a given item universe." | Final output or pre-filter input | Pre-filtering input changes `len(data)` and therefore the threshold denominator — dangerous unless question says so. Output filter is safer. |

---

## 1. Apriori (`apriori.py`)

Entry: `apriori_trie(transactions, min_sup)` → `{"itemsets_by_k": {k: [((itemset), support), ...]}, "total_frequent", "max_k", "min_sup_count"}`.

| # | Likely ask | Where (current lines) | Watch out / test |
|---|---|---|---|
| A1 **H** | Maximum itemset length `max_len` | `apriori_trie` while loop (224–231): `while k <= max_len`; optionally also slice `itemsets_by_k` at return | If `max_len=1`, loop must never run; `max_k` must be capped. Keep `min_sup_count` value. |
| A2 **H** | Minimum itemset length `min_len` | Filter `itemsets_by_k` at return (235–240); recompute `total_frequent`, `max_k` | Don't skip building lower levels. Test `min_len=2` on 5-txn toy → `{(1,2):2, (2,4):2}`, `total_frequent=2`, `max_k=2`. |
| A3 **H** | Itemsets containing item `x` (e.g., "milk") | Filter in `collect_frequent_itemsets` (160–174) or at return in `apriori_trie` | Support counts stay identical. Recompute `total_frequent`/`max_k`. Decide whether `x` itself is reported when `min_len > 1`. |
| A4 **M** | Print support as count and % | `collect_frequent_itemsets` / return formatting | `% = support / len(transactions) * 100` using original transaction count, not `active_txns`. |
| A5 **M** | Top-N itemsets overall by support | After collecting all levels, flatten, sort by `(-support, itemset)`, take N | Keep per-level structure if asked, or return flat; be explicit in output. |
| A6 **M** | Validate/adjust `min_sup` handling | Line 213 `math.ceil(min_sup * len(transactions))` | Reject `<=0`, `>1`; if count semantics requested, bypass `ceil`. |
| A7 **M** | Debug: print candidates generated and those pruned per level | `generate_candidates` (73–105) around `all_subsets_frequent`; `prune_trie` (137–158) | `generate_candidates` returns only count, not names; either print inside or return list. |
| A8 **M** | Support sum / support of patterns containing an item | Return stage or iterate `itemsets_by_k` | Sum of supports is not same as transaction count. |
| A9 **M** | Normalise raw transactions (sorted + unique) inside `apriori_trie` | Before line 213 (loader already does it; direct tuples may not be) | Fixes duplicate double-count in `build_level_1` (36–52) and order assumption in `count_support_single_scan` (107–135). Test with `[(2,1,1),(1,2)]`. |
| A10 **L** | "Change support counting to occurrences instead of transactions" | `count_support_single_scan` (107–135) / `build_level_1` | Not standard Apriori; clarify the definition before implementing. |
| A11 **L** | "Ignore single-item transactions / include only transactions with ≥ m items" | `filter_transactions` (198–205) or before line 213 | If done before threshold denominator, `min_sup_count` changes. |
| A12 **L** | Floor vs ceil rounding of threshold | Line 213: `math.ceil` → `int(...)` | Off-by-one threshold changes output on some datasets. |

**Apriori key facts to recite:** candidate join at depth `k-2`; subset pruning loop `range(len(prefix))` intentionally checks only the `k-2` prefix-drop subsets; `filter_transactions` drops txns `<2` items but denominator stays original; support stored on trie leaf node; `prune_trie` collapses empty branches.

---

## 2. FP-Growth (`fpgrowth.py`)

Entry: `fpgrowth(transactions, min_sup)` → `{sorted_itemset_tuple: support_count}` (flat dict, no length grouping).

| # | Likely ask | Where (current lines) | Watch out / test |
|---|---|---|---|
| F1 **H** | Maximum pattern length `max_len` | `fpgrowth` (196–208) gets new param, passed to `mine_tree` (161–193). Must edit **both**: single-path branch (164–176) combinations `size` upper bound; recursive branch (181–193) record only if `len(new_prefix) <= max_len` and recurse only if `< max_len` | **Biggest trap in the codebase**: missing the single-path branch breaks small/conditional trees. Test 5-txn toy with `max_len=2` → same 6 itemsets as Apriori capped at 2. |
| F2 **H** | Minimum pattern length `min_len` | Filter final dict in `fpgrowth()` (207–208) | Do not skip recording shorter prefixes during recursion — they are needed to build longer patterns. |
| F3 **H** | Patterns containing item `x` | Final dict comprehension in `fpgrowth()` | Supports unchanged. |
| F4 **M** | Debug/print conditional pattern bases during mining | In `mine_tree` after `cond_patterns = extract_prefix_paths(entry.head)` (line 187), before `build_fptree` | Show item, paths, counts. Add `debug=False` parameter. Test on `[(1,2,3),(1,2),(1,3)]`. |
| F5 **M** | Return conditional pattern bases (or conditional trees) as part of output | `mine_tree` can accept optional collector dict; or return it via `fpgrowth` | Keyed by extension pattern (`new_prefix`), value list of `(path, count)`. |
| F6 **M** | Print conditional FP-tree / header support totals | After `cond_root, cond_header = build_fptree(...)` (191) | Show `{item: entry.support}` from `cond_header`. |
| F7 **M** | Support count + percentage | Dict has counts; percentage `count / len(transactions) * 100` | Use original transaction count. |
| F8 **M** | Top-N / sort results by support | Output stage | No `max_k` exists in return; compute `max(len(s) for s in result, default=0)`. |
| F9 **M** | Explain/print when single-path shortcut triggers | In `mine_tree` line 164 branch | Debug only; do not remove the shortcut unless asked — it's core. |
| F10 **L** | Validate `min_sup` / change rounding | Line 201 `math.ceil(min_sup * len(transactions))` | Same as Apriori. |
| F11 **L** | Trace recursion depth/prefix | Start/end of `mine_tree` | `prefix` is in extension order; stored keys are `tuple(sorted(...))`. |
| F12 **L** | Exclude patterns of certain length or containing two given items | Output filter | Simple comprehension works; don't alter mining. |

**FP-Growth key facts:** two-pass `build_fptree`; `HeaderEntry` linked list via `node_link`; top-level calls use `weighted=False`, conditional calls use `weighted=True` with `(path, count)` pairs; `extract_prefix_paths` walks parents; single-path support = `min(node.count for chosen)`; `entry.support` is the header total recorded for `new_prefix`.

---

## 3. GSP (`gsp.py`)

Entry: `gsp(sequences, min_sup)` → `{sequence_tuple: support_count}`.

| # | Likely ask | Where (current lines) | Watch out / test |
|---|---|---|---|
| G1 **H** | Maximum sequence length `max_len` | `gsp` loop (143–159): `while current_level and k <= max_len` | If `max_len=1`, level-1 results still returned, loop never runs. Final filter also works. |
| G2 **H** | Minimum sequence length `min_len` | Filter returned `frequent` dict | Don't restrict mining. |
| G3 **H** | Sequences containing a given item | Filter returned dict | Supports unchanged. |
| G4 **M** | Support count + percentage | Counts exist; `count / len(sequences) * 100` | Use original sequence count, not level-1 or filtered. |
| G5 **M** | Print candidates before/after pruning, or candidates vs support counts per level | In `gsp` loop (145–158) around `generate_candidates` and after `counts = count_support_single_scan(...)` | Candidates are a `set`/list — sort before printing for determinism. |
| G6 **M** | Print sequences matched for a candidate (debug matching) | `count_support_single_scan` `search` inner function (94–107) | `matched` set ensures one count per sequence; keep that invariant. |
| G7 **H** | **Order/repeats:** exam dataset/question requires sequence order or repeated items per line | `load_sequences` line 34 currently `sorted(set(int(x) for x in line.split()))` → change to `tuple(int(x) for x in line.split())` (no sort, no set) | Classic trap. Also see G8: candidate join skips `left[-1] == right[-1]`, so repeated-item extensions like `(1,1)` cannot be generated without modifying `generate_candidates` (line 58). For extensions with a **different** item, order works after loader fix. Test `[(1,2,3),(2,1,3),(1,3,2),(1,2,3),(3,2,1)]`. |
| G8 **L** | Allow repeated items in GSP candidate generation | `generate_candidates` line 58 `if left == right or left[-1] == right[-1]: continue` | Need to allow repeated extension (e.g. `left == right` for `(1,1)`) while still pruning every `(k-1)`-subsequence. Verify against `brute_force`. |
| G9 **M** | Return support as matching sequence IDs | `count_support_single_scan` returns counts only; extend to collect IDs | Validate against brute force; a sequence must count at most once per candidate. |
| G10 **M** | Top-N / sorted output | Output stage | Deterministic tie-break. |
| G11 **L** | Validate `min_sup` / change ceil to floor/count | Line 124 | Same threshold trap. |
| G12 **L** | Min support based on occurrences within a sequence rather than per-sequence | `count_support_single_scan` / level-1 `set(seq)` usage | Current semantics = each sequence contributes at most once. Clarify before changing. |
| G13 **M** | Skip length-1 items from output or return only pairs+ | Filter final dict | Same as min length. |

**GSP key facts:** level 1 counts each item once per sequence (`set(seq)`); join groups by `seq[:-1]` (shared prefix of length `k-2`) → candidate `left + (right[-1],)` → prune if any `(k-1)`-subsequence missing from `previous_set`; support = subsequence match via trie + DFS with `matched` set.

---

## 4. PrefixSpan (`prefixspan.py`)

Entry: `prefixspan(sequences, min_sup)` → `{sequence_tuple: support_count}`.

| # | Likely ask | Where (current lines) | Watch out / test |
|---|---|---|---|
| P1 **H** | Maximum pattern length `max_len` | `prefixspan` signature → nested `mine(database, prefix)` start: `if len(prefix) >= max_len: return`; pass through | If `max_len=1`, `mine` records 1-item patterns then child recursion stops (prefix len 1). Check `max_len=0` gives `{}`. |
| P2 **H** | Minimum pattern length | Filter result at end of `prefixspan` | Don't stop recursion early. |
| P3 **H** | Filter patterns containing item `x` | Filter result dict | Supports unchanged. |
| P4 **M** | Print current prefix at each recursive call | Start of `mine` (57) | Add `debug=False` parameter to `prefixspan` and closure. |
| P5 **M** | Print the projected database for each extension | Inside `for item in sorted(frequent_items):` (85–90) after `projections` built | Show `item`, `projections[item]`, `counts[item]`. |
| P6 **M** | Support count + percentage | `counts[item]` is count; percentage `counts[item] / len(sequences) * 100` | Use original `sequences` length (closure), **not** `len(database)` of the projected DB. |
| P7 **H** | Preserve order / repeated items | `load_sequences` line 34 change to raw tuple without `sorted`/`set` | Unlike GSP, PrefixSpan logic handles repeats correctly (projection uses first-occurrence suffix; `used` prevents double-processing per sequence). Verify with brute force on order-sensitive data and repeats like `(1,1,2)`. |
| P8 **M** | Debug: show projection construction step | Lines 75–82 inside per-sequence loop | Only print when `item in projections`. |
| P9 **M** | Return projected databases (for each pattern) | Collect in optional dict inside `mine` | Key = prefix, value = list of suffix tuples. |
| P10 **M** | Top-N / sorted output | Output stage | Same as others. |
| P11 **M** | Disable debug output cleanly again | Use `debug` flag; remove prints before final run | Exam may ask "add prints, then turn them off". |
| P12 **L** | Validate `min_sup`, change rounding | Line 54 | Same threshold trap. |
| P13 **L** | Stop recursion when extension support drops / no frequent items | Already handled: `if not frequent_items: return` (69–70); `if projections[item]: mine(...)` (89–90) | Good to explain; ensure edits don't bypass it. |

**PrefixSpan key facts:** nested closure `mine(database, prefix)`; `counts` counts each item once per sequence in projected DB; projection appends `seq[index+1:]` only if suffix non-empty; each item projected once per sequence via `used`; result key is `prefix + (item,)` (extension order, not sorted).

---

## 5. Highest-probability combos (most likely exam questions)

1. **Apriori:** "Limit max itemset length to `L` **and** only report itemsets containing item `X` with support percentage." → A1 + A3 + A4.
2. **FP-Growth:** "Add max pattern length `L` and print/return conditional pattern bases." → F1 + F4/F5 (remember both branches).
3. **GSP:** "Add max sequence length `L` and show support count + percentage." → G1 + G4.
4. **PrefixSpan:** "Add max pattern length `L`, print current prefix and projected DB during recursion, then disable prints." → P1 + P4 + P5 + P11.
5. **Sequence loader twist:** "Dataset contains order-sensitive sequences with repeated items." → G7 (+ G8 if repeats needed) / P7.
6. **Threshold twist:** "User passes minimum support as a count, not a fraction; validate input." → C6 (all four).

## 6. Exam-day implementation rules

- Add new parameters **with defaults** so the base call still works unchanged: `max_len=None`, `debug=False`.
- Make changes at the **recording/output boundary** first (filtering results is safe); only touch candidate generation/recursion when the task explicitly requires it.
- After editing, rerun the original toy check plus one targeted edge case:
  - Apriori 5-txn `min_sup=0.4` → 6 itemsets: `(1,):3,(2,):4,(3,):2,(4,):2,(1,2):2,(2,4):2`.
  - FP-Growth same dataset → exact same 6 dict entries.
  - GSP/PrefixSpan same 5 sequences → exact same 6 entries.
- Recompute any derived summary fields (`total_frequent`, `max_k`) after filtering.
- Never use `len(active_txns)` / `len(projected_db)` for support percentage — use original dataset length saved at entry.
- Keep return shapes consistent with what the question asks; if it asks for printing only, don't break the return value.
