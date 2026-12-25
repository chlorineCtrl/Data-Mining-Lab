"""
CSE 906 Midterm 2 — EXAM COPY of apriori.py (stripped, stdlib only).

Base code runs as-is. Every "# HOOK-" block is only a commented suggestion.
HOW TO USE IN THE EXAM HALL
  1. Set DATASET and MIN_SUP at the bottom of this file.
  2. Ctrl+F for a question keyword, or for "# HOOK-", and read the "# Q:" lines.
  3. If a HOOK matches the question: uncomment its code, and where marked
     "REPLACE", delete the original line it replaces.
  4. Hooks numbered (1/2), (2/2)... must ALL be applied.
Base behavior check: run quickcheck.py (12/12 must pass).
"""

# SEARCH INDEX (Ctrl+F "# HOOK-")
#   HOOK-A1  max itemset length / at most L items ...... apriori_trie signature + while loop
#   HOOK-A2  minimum itemset length .................... output hooks before return
#   HOOK-A3  only itemsets containing item X ........... output hooks before return
#   HOOK-A4  print support count and percentage ........ output hooks before return
#   HOOK-A5  top-N / highest support itemsets .......... output hooks before return
#   HOOK-A6  validate min_sup / support given as count . top of apriori_trie
#   HOOK-A7  debug: print candidates / frequent per k ... apriori_trie main loop
#   HOOK-A9  normalise raw transactions (sort + dedup) .. top of apriori_trie

import gzip
import math
from collections import defaultdict


class TrieNode:
    """Single node inside the Apriori prefix Trie."""
    __slots__ = ("item", "children", "support", "is_end")

    def __init__(self, item=None, is_end=False):
        self.item = item
        self.children = {}
        self.support = 0
        self.is_end = is_end


class AprioriTrie:
    """Prefix Trie that stores candidates and counts support in one scan per level."""

    def __init__(self):
        self.root = TrieNode()

    def build_level_1(self, transactions, min_sup_count):
        """Scan transactions once to find all frequent 1-itemsets."""
        counts = defaultdict(int)
        for txn in transactions:
            for item in txn:
                counts[item] += 1

        frequent_items = sorted(
            (item, cnt) for item, cnt in counts.items() if cnt >= min_sup_count
        )

        for item, cnt in frequent_items:
            node = TrieNode(item=item, is_end=True)
            node.support = cnt
            self.root.children[item] = node

        return len(frequent_items)

    def has_itemset(self, itemset):
        """Return True if a sorted itemset is currently stored in the Trie."""
        node = self.root
        for item in itemset:
            node = node.children.get(item)
            if node is None:
                return False
        return node.is_end

    def _collect_nodes_at_depth(self, node, prefix, target_depth, depth, out):
        """Collect (prefix_list, node) pairs at a specific depth in the Trie."""
        if depth == target_depth:
            out.append((prefix, node))
            return
        for item in sorted(node.children):
            self._collect_nodes_at_depth(
                node.children[item], prefix + [item], target_depth, depth + 1, out
            )

    def generate_candidates(self, k):
        """Join frequent (k-1)-itemsets sharing a (k-2)-prefix and prune via subsets."""
        candidate_count = 0
        prefix_nodes = []
        self._collect_nodes_at_depth(self.root, [], k - 2, 0, prefix_nodes)

        for prefix, parent_node in prefix_nodes:
            child_items = sorted(parent_node.children)
            if len(child_items) < 2:
                continue

            for i in range(len(child_items)):
                left_item = child_items[i]
                left_children = parent_node.children[left_item].children
                base = prefix + [left_item]

                for j in range(i + 1, len(child_items)):
                    right_item = child_items[j]
                    candidate = base + [right_item]

                    # Apriori property: every (k-1)-subset of a valid candidate must be frequent
                    all_subsets_frequent = True
                    for skip_idx in range(len(prefix)):
                        subset = candidate[:skip_idx] + candidate[skip_idx + 1:]
                        if not self.has_itemset(subset):
                            all_subsets_frequent = False
                            break

                    if all_subsets_frequent:
                        left_children[right_item] = TrieNode(item=right_item, is_end=True)
                        candidate_count += 1

        return candidate_count

    def count_support_single_scan(self, transactions, k):
        """Count support of all k-candidates with a single pass over transactions."""
        root = self.root
        last_depth = k - 1

        def count_in_transaction(node, start_idx, depth, txn, txn_len):
            children = node.children
            if not children:
                return

            if depth == last_depth:
                for idx in range(start_idx, txn_len):
                    leaf = children.get(txn[idx])
                    if leaf is not None:
                        leaf.support += 1
                return

            # Stop early if fewer items remain in txn than levels left in the Trie
            items_needed = k - depth
            limit = txn_len - items_needed + 1
            for idx in range(start_idx, limit):
                child = children.get(txn[idx])
                if child is not None:
                    count_in_transaction(child, idx + 1, depth + 1, txn, txn_len)

        for txn in transactions:
            txn_len = len(txn)
            if txn_len >= k:
                count_in_transaction(root, 0, 0, txn, txn_len)

    def prune_trie(self, k, min_sup_count):
        """Remove infrequent k-candidates and empty branches; return surviving count."""
        def prune(node, depth):
            if depth == k - 1:
                dead_items = [
                    item for item, child in node.children.items()
                    if child.support < min_sup_count
                ]
                for item in dead_items:
                    del node.children[item]
                return len(node.children) == 0

            dead_items = [
                item for item, child in node.children.items()
                if prune(child, depth + 1)
            ]
            for item in dead_items:
                del node.children[item]
            return len(node.children) == 0

        prune(self.root, 0)
        return len(self.collect_frequent_itemsets(k))

    def collect_frequent_itemsets(self, k):
        """Return sorted list of (itemset_tuple, support) at level k."""
        results = []

        def walk(node, path, depth):
            if depth == k:
                if node.is_end and node.support > 0:
                    results.append((tuple(path), node.support))
                return
            for item in sorted(node.children):
                walk(node.children[item], path + [item], depth + 1)

        walk(self.root, [], 0)
        results.sort()
        return results


def load_transactions(filepath):
    """Read a transaction file (.dat or .dat.gz) into a list of sorted integer tuples."""
    transactions = []
    open_file = gzip.open if filepath.endswith(".gz") else open

    with open_file(filepath, "rt", encoding="utf-8", errors="ignore") as f:
        for line in f:
            stripped = line.strip()
            if not stripped:
                continue

            unique_items = set()
            for token in stripped.split():
                unique_items.add(int(token))

            if unique_items:
                transactions.append(tuple(sorted(unique_items)))

    return transactions


def filter_transactions(transactions, frequent_1_items):
    """Keep only frequent 1-items and drop transactions shorter than 2 items."""
    filtered = []
    for txn in transactions:
        reduced = tuple(item for item in txn if item in frequent_1_items)
        if len(reduced) >= 2:
            filtered.append(reduced)
    return filtered


def apriori_trie(transactions, min_sup):  # HOOK-A1 (1/2): add ", max_len=None"
    """Run Trie-based Apriori and return frequent itemsets grouped by length k."""
    # HOOK-A9 · Q: "input may contain duplicate items" / "transactions are unsorted"
    #   Uncomment next line to normalise raw transactions (sort and dedup each txn):
    # transactions = [tuple(sorted(set(t))) for t in transactions]

    # HOOK-A6 · Q: "validate min_sup" / "reject invalid support value"
    #   Uncomment next 2 lines:
    # if not (0 < min_sup <= 1):
    #     raise ValueError("min_sup must be a fraction in (0, 1]")

    if not transactions:
        return {"itemsets_by_k": {}, "total_frequent": 0, "max_k": 0, "min_sup_count": 0}

    # HOOK-A6 · Q: "minimum support is given as a COUNT, not a fraction"
    #   REPLACE the next line with the commented line below:
    min_sup_count = math.ceil(min_sup * len(transactions))
    # min_sup_count = int(min_sup) if min_sup > 1 else math.ceil(min_sup * len(transactions))

    trie = AprioriTrie()
    itemsets_by_k = {}

    if trie.build_level_1(transactions, min_sup_count) == 0:
        return {"itemsets_by_k": {}, "total_frequent": 0, "max_k": 0, "min_sup_count": min_sup_count}

    itemsets_by_k[1] = trie.collect_frequent_itemsets(1)
    active_txns = filter_transactions(transactions, set(trie.root.children.keys()))

    k = 2
    while True:  # HOOK-A1 (2/2): REPLACE this line with the commented line below
    # while max_len is None or k <= max_len:
        if trie.generate_candidates(k) == 0:
            break
        # HOOK-A7 · Q: "print candidates generated at each level" / "debug candidate generation"
        #   Uncomment next 3 lines:
        # _nodes = []
        # trie._collect_nodes_at_depth(trie.root, [], k, 0, _nodes)
        # print(f"k={k} candidates:", [tuple(p) for p, _ in _nodes])

        trie.count_support_single_scan(active_txns, k)
        if trie.prune_trie(k, min_sup_count) == 0:
            break
        # HOOK-A7b · Q: "print surviving / frequent itemsets per level" / "debug pruning"
        #   Uncomment next line:
        # print(f"k={k} frequent:", trie.collect_frequent_itemsets(k))
        itemsets_by_k[k] = trie.collect_frequent_itemsets(k)
        k += 1

    # ==================== OUTPUT HOOKS (apply any combination) ====================
    # HOOK-A2 · Q: "minimum itemset length L" / "only itemsets of length >= L"
    #   Uncomment and set L:
    # itemsets_by_k = {k: v for k, v in itemsets_by_k.items() if k >= L}

    # HOOK-A3 · Q: "only itemsets containing item X" / "must include item 5"
    #   Uncomment and set x (change to "x not in it" to EXCLUDE item x):
    # itemsets_by_k = {k: [(it, s) for it, s in v if x in it] for k, v in itemsets_by_k.items()}
    # itemsets_by_k = {k: v for k, v in itemsets_by_k.items() if v}   # drop empty levels

    # HOOK-A4 · Q: "print support as count and percentage" / "show support % per itemset"
    #   Uncomment these 4 lines:
    # n_total = len(transactions)
    # for k in sorted(itemsets_by_k):
    #     for it, s in itemsets_by_k[k]:
    #         print(it, "count:", s, "support: %.2f%%" % (s / n_total * 100))

    # HOOK-A5 · Q: "top N most frequent itemsets" / "sort by support descending"
    #   Uncomment these 4 lines and set N:
    # flat = [(it, s) for k in sorted(itemsets_by_k) for it, s in itemsets_by_k[k]]
    # flat.sort(key=lambda p: (-p[1], p[0]))
    # for it, s in flat[:N]:
    #     print(it, s)
    # ==============================================================================

    total_frequent = sum(len(items) for items in itemsets_by_k.values())
    max_k = max(itemsets_by_k) if itemsets_by_k else 0
    return {
        "itemsets_by_k": itemsets_by_k,
        "total_frequent": total_frequent,
        "max_k": max_k,
        "min_sup_count": min_sup_count,
    }


if __name__ == "__main__":
    DATASET = "data.dat"   # <-- EDIT: path to sir's dataset (.dat or .dat.gz)
    MIN_SUP = 0.4          # <-- EDIT: minimum support fraction
    txns = load_transactions(DATASET)
    print("transactions loaded:", len(txns))
    res = apriori_trie(txns, MIN_SUP)
    print("total_frequent:", res["total_frequent"], "max_k:", res["max_k"],
          "min_sup_count:", res["min_sup_count"])
    for k in sorted(res["itemsets_by_k"]):
        for itemset, support in res["itemsets_by_k"][k]:
            print(k, itemset, support)
