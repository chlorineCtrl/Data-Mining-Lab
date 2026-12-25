# Practice Status

Last updated: 2026-12-25

## Files inspected

| File | Lines | Entry point | Input | Output |
|---|---:|---|---|---|
| `apriori.py` | 385 | `apriori_trie(transactions, min_sup)` | list of sorted unique int tuples | `{"itemsets_by_k": {k: [((items), support), ...]}, "total_frequent", "max_k", "min_sup_count"}` |
| `fpgrowth.py` | 643 | `fpgrowth(transactions, min_sup)` | list of sorted unique int tuples | `{itemset_tuple: support_count}` |
| `gsp.py` | 354 | `gsp(sequences, min_sup)` | list of int tuples (sequences) | `{sequence_tuple: support_count}` |
| `prefixspan.py` | 285 | `prefixspan(sequences, min_sup)` | list of int tuples (sequences) | `{sequence_tuple: support_count}` |

Originals left in place at the workspace root and treated as read-only. No originals modified.

## Environment

- `.venv/` created with `/usr/bin/python3` (Python 3.14.4).
- No third-party packages installed (stdlib only). `matplotlib` absent in venv → `HAS_MATPLOTLIB = False` for all four modules; has no effect on core algorithms or `verify_correctness()`.
- Benchmark/plot functions (`run_benchmarks`, `save_plots`, `create_pdf_report`, `benchmark*`) require `datasets/` files that are not present; they are NOT used for correctness testing.

## Existing tests run (venv)

| Algorithm | Test | Result |
|---|---|---|
| Apriori | `verify_correctness()` — 5-txn (6 itemsets), 9-txn (13 itemsets) | PASS |
| FP-Growth | `verify_correctness()` — 5-txn (6 itemsets), 9-txn (13 itemsets) | PASS |
| GSP | `verify_correctness()` — 5-txn textbook + ordered vs brute-force (0.4, 0.6) | PASS |
| PrefixSpan | `verify_correctness()` — 5-txn textbook + ordered vs brute-force (0.4, 0.6) | PASS |

## Important implementation-specific notes / risks

- All 4 convert `min_sup` (fraction) to a count with `math.ceil(min_sup * len(data))`. If an exam asks for "minimum support count", do not re-apply `ceil`.
- Loaders for all 4 do `sorted(set(int(x) for x in line.split()))` per non-empty line. Duplicates are removed and order is normalized per line. For GSP/PrefixSpan this means **within-line order is lost** — a line `"3 1 2"` becomes `(1, 2, 3)`. If the exam dataset has order-significant sequences not in ascending token order, the loader must be changed (remove `sorted`, possibly `set`) — verify against dataset spec first.
- Apriori support counting (`count_support_single_scan`) assumes transactions are sorted and deduped. Passing raw tuples with duplicates/unsorted items breaks counts.
- Apriori candidate generation checks only `k-2` subsets (drop one prefix item) in `generate_candidates`; the other two `(k-1)`-subsets are guaranteed frequent by construction. Looks like a bug, is an optimization.
- Apriori `filter_transactions` drops transactions with < 2 items for counting speed, but `len(transactions)` (original) is still the support denominator.
- FP-Growth `mine_tree` uses a single-path shortcut with `itertools.combinations`; support = min node count along chosen path. Do not break this when modifying recursion (e.g. max length, filters).
- FP-Growth `extract_prefix_paths` builds conditional pattern bases from node-link chains walking parent pointers.
- GSP/PrefixSpan count support per sequence (a sequence contributes at most once to a candidate's support, via `matched` set / projected DB entry per sequence). Preserve that when modifying.
- Apriori/FP-Growth treat transactions as itemsets; GSP/PrefixSpan treat them as ordered sequences.
- Each `.py` `__main__` runs benchmarks needing `datasets/`; do not run files directly as a test.

## Suggested practice order

1. Apriori — max itemset length (Exercise 1)
2. Apriori — filter by required item / support output
3. FP-Growth — max pattern length
4. FP-Growth — conditional pattern base debug
5. GSP — max sequence length
6. GSP — support count + percentage
7. PrefixSpan — max pattern length
8. PrefixSpan — projected database debug
9. Combined modifications (length + support/filter)
10. Timed 90-minute mock exam

## Practice materials created

- `LIKELY_MODIFICATION_HOOKS.md` — per-algorithm modification hook tables (Apriori, FP-Growth, GSP, PrefixSpan) + cross-cutting hooks + likely exam combos.
- `EXAM_INSTRUCTIONS.md` — exam logistics and reminders.
- `usb_kit/` — exam USB kit: pristine base copies (`00_base/`), `quickcheck.py` (12 checks, all passing), tiny datasets + `EXPECTED.md`, `CHEATSHEET.md`, `SNIPPETS.md`, `README_FIRST.md`, zip backup.

## Open question for user

- Whether they want a separate `data_mining_practice/` folder with copies of originals, or keep originals in root as read-only (current setup: originals in root, exercises in `exercises/`).
