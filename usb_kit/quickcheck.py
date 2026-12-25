#!/usr/bin/env python3
"""
Offline sanity checks for the four Data Mining base algorithms.

- Standard library only.
- Inline data only (no dataset files needed).
- Checks ORIGINAL / base behaviour. Run it right after copying the files, and
  again after edits that are supposed to keep the base output unchanged.

Usage (from the folder containing the .py files):
    python quickcheck.py
"""
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
# Import priority: current working directory, this file's folder, exam copies,
# base copies, working copies, then the parent folder.
CANDIDATE_DIRS = [
    os.getcwd(),
    HERE,
    os.path.join(HERE, "03_exam_copies"),
    os.path.join(HERE, "00_base"),
    os.path.join(HERE, "01_work"),
    os.path.dirname(HERE),
]
for _p in reversed(CANDIDATE_DIRS):
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)

RESULTS = []


def check(name, fn):
    try:
        fn()
        RESULTS.append((name, True, ""))
        print(f"PASS  {name}")
    except Exception as exc:  # show the failure, keep testing the rest
        RESULTS.append((name, False, f"{type(exc).__name__}: {exc}"))
        print(f"FAIL  {name}: {type(exc).__name__}: {exc}")


def mod(name):
    return __import__(name)


def brute_force(sequences, min_count):
    """Independent reference: every subsequence, support = number of sequences containing it."""
    support = defaultdict(set)
    for seq_id, seq in enumerate(sequences):
        subseqs = {()}
        for item in seq:
            subseqs |= {s + (item,) for s in subseqs}
        for subseq in subseqs:
            if subseq:
                support[subseq].add(seq_id)
    return {
        subseq: len(ids)
        for subseq, ids in support.items()
        if len(ids) >= min_count
    }


# ---------------------------------------------------------------------------
# Apriori
# ---------------------------------------------------------------------------
def apriori_toy_5():
    ap = mod("apriori")
    txns = [(1, 2, 5), (2, 4), (2, 3), (1, 2, 4), (1, 3)]
    res = ap.apriori_trie(txns, 0.4)
    assert res["min_sup_count"] == 2, res["min_sup_count"]
    assert dict(res["itemsets_by_k"][1]) == {(1,): 3, (2,): 4, (3,): 2, (4,): 2}
    assert dict(res["itemsets_by_k"][2]) == {(1, 2): 2, (2, 4): 2}
    assert set(res["itemsets_by_k"]) == {1, 2}
    assert res["total_frequent"] == 6 and res["max_k"] == 2


def apriori_toy_9():
    ap = mod("apriori")
    txns = [
        (1, 2, 5), (2, 4), (2, 3), (1, 2, 4), (1, 3),
        (2, 3), (1, 3), (1, 2, 3, 5), (1, 2, 3),
    ]
    res = ap.apriori_trie(txns, 2 / 9)
    assert len(res["itemsets_by_k"][1]) == 5
    assert len(res["itemsets_by_k"][2]) == 6
    assert set(dict(res["itemsets_by_k"][3])) == {(1, 2, 3), (1, 2, 5)}
    assert res["total_frequent"] == 13 and res["max_k"] == 3


def apriori_edges():
    ap = mod("apriori")
    empty = ap.apriori_trie([], 0.4)
    assert empty["itemsets_by_k"] == {} and empty["total_frequent"] == 0
    none_freq = ap.apriori_trie([(1, 2), (3, 4)], 0.6)
    assert none_freq["itemsets_by_k"] == {} and none_freq["total_frequent"] == 0


# ---------------------------------------------------------------------------
# FP-Growth
# ---------------------------------------------------------------------------
def fpgrowth_toy_5():
    fp = mod("fpgrowth")
    txns = [(1, 2, 5), (2, 4), (2, 3), (1, 2, 4), (1, 3)]
    res = fp.fpgrowth(txns, 0.4)
    expected = {(1,): 3, (2,): 4, (3,): 2, (4,): 2, (1, 2): 2, (2, 4): 2}
    assert res == expected, res


def fpgrowth_toy_9():
    fp = mod("fpgrowth")
    txns = [
        (1, 2, 5), (2, 4), (2, 3), (1, 2, 4), (1, 3),
        (2, 3), (1, 3), (1, 2, 3, 5), (1, 2, 3),
    ]
    res = fp.fpgrowth(txns, 2 / 9)
    assert len(res) == 13, len(res)
    assert res[(1, 2, 3)] == 2 and res[(1, 2, 5)] == 2


def fpgrowth_edges():
    fp = mod("fpgrowth")
    assert fp.fpgrowth([], 0.4) == {}
    assert fp.fpgrowth([(1, 2), (3, 4)], 0.6) == {}


# ---------------------------------------------------------------------------
# GSP
# ---------------------------------------------------------------------------
def gsp_toy_5():
    gs = mod("gsp")
    seqs = [(1, 2, 5), (2, 4), (2, 3), (1, 2, 4), (1, 3)]
    expected = {(1,): 3, (2,): 4, (3,): 2, (4,): 2, (1, 2): 2, (2, 4): 2}
    assert gs.gsp(seqs, 0.4) == expected


def gsp_order_vs_bruteforce():
    gs = mod("gsp")
    seqs = [(1, 2, 3), (2, 1, 3), (1, 3, 2), (1, 2, 3), (3, 2, 1)]
    for min_sup in (0.4, 0.6):
        min_count = math.ceil(min_sup * len(seqs))
        assert gs.gsp(seqs, min_sup) == brute_force(seqs, min_count), min_sup


def gsp_edges():
    gs = mod("gsp")
    assert gs.gsp([], 0.4) == {}
    assert gs.gsp([(1, 2), (3, 4)], 0.6) == {}


# ---------------------------------------------------------------------------
# PrefixSpan
# ---------------------------------------------------------------------------
def prefixspan_toy_5():
    ps = mod("prefixspan")
    seqs = [(1, 2, 5), (2, 4), (2, 3), (1, 2, 4), (1, 3)]
    expected = {(1,): 3, (2,): 4, (3,): 2, (4,): 2, (1, 2): 2, (2, 4): 2}
    assert ps.prefixspan(seqs, 0.4) == expected


def prefixspan_order_vs_bruteforce():
    ps = mod("prefixspan")
    seqs = [(1, 2, 3), (2, 1, 3), (1, 3, 2), (1, 2, 3), (3, 2, 1)]
    for min_sup in (0.4, 0.6):
        min_count = math.ceil(min_sup * len(seqs))
        assert ps.prefixspan(seqs, min_sup) == brute_force(seqs, min_count), min_sup


def prefixspan_edges():
    ps = mod("prefixspan")
    assert ps.prefixspan([], 0.4) == {}
    assert ps.prefixspan([(1, 2), (3, 4)], 0.6) == {}


TESTS = [
    ("Apriori   toy 5-txn (min_sup 0.4)", apriori_toy_5),
    ("Apriori   toy 9-txn (min_sup 2/9)", apriori_toy_9),
    ("Apriori   empty / no-frequent edges", apriori_edges),
    ("FP-Growth toy 5-txn (min_sup 0.4)", fpgrowth_toy_5),
    ("FP-Growth toy 9-txn (min_sup 2/9)", fpgrowth_toy_9),
    ("FP-Growth empty / no-frequent edges", fpgrowth_edges),
    ("GSP       toy 5-seq (min_sup 0.4)", gsp_toy_5),
    ("GSP       order-sensitive vs brute force", gsp_order_vs_bruteforce),
    ("GSP       empty / no-frequent edges", gsp_edges),
    ("PrefixSpan toy 5-seq (min_sup 0.4)", prefixspan_toy_5),
    ("PrefixSpan order-sensitive vs brute force", prefixspan_order_vs_bruteforce),
    ("PrefixSpan empty / no-frequent edges", prefixspan_edges),
]


def main():
    print("Data Mining quickcheck (base behaviour)")
    print("=" * 50)
    for name, fn in TESTS:
        check(name, fn)
    passed = sum(1 for _, ok, _ in RESULTS if ok)
    total = len(RESULTS)
    print("=" * 50)
    print(f"{passed}/{total} checks passed")
    if passed != total:
        print("Failed checks:")
        for name, ok, err in RESULTS:
            if not ok:
                print(f"  - {name}: {err}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
