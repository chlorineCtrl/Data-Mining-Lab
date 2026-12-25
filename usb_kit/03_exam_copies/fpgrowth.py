"""
CSE 906 Midterm 2 — EXAM COPY of fpgrowth.py (stripped, stdlib only).

Base code runs as-is. Every "# HOOK-" block is only a commented suggestion.
HOW TO USE IN THE EXAM HALL
  1. Set DATASET and MIN_SUP at the bottom of this file.
  2. Ctrl+F for a question keyword, or for "# HOOK-", and read the "# Q:" lines.
  3. If a HOOK matches the question: uncomment its code, and where marked
     "REPLACE", delete the original line it replaces.
  4. Hooks numbered (1/6), (2/6)... must ALL be applied.
Base behavior check: run quickcheck.py (12/12 must pass).
"""

# SEARCH INDEX (Ctrl+F "# HOOK-")
#   HOOK-F1  max pattern length / patterns up to L ...... 6 spots in fpgrowth + mine_tree
#   HOOK-F2  minimum pattern length .................... output hooks before return
#   HOOK-F3  only patterns containing item X ........... output hooks before return
#   HOOK-F4  debug: print conditional pattern bases .... mine_tree after extract_prefix_paths
#   HOOK-F5  return conditional pattern bases .......... note at HOOK-F4
#   HOOK-F6  debug: conditional FP-tree / header ....... mine_tree after build_fptree
#   HOOK-F7  print support count and percentage ........ output hooks before return
#   HOOK-F8  top-N / sort by support ................... output hooks before return
#   HOOK-F9  debug: single-path shortcut ............... start of mine_tree
#   HOOK-F10 validate min_sup / support given as count . top of fpgrowth

import gzip
import math
from collections import defaultdict
from itertools import combinations


class FPNode:
    """Single node inside an FP-Tree."""
    __slots__ = ("item", "count", "parent", "children", "node_link")

    def __init__(self, item=None, count=0, parent=None):
        self.item = item
        self.count = count
        self.parent = parent
        self.children = {}
        self.node_link = None


class HeaderEntry:
    """Tracks total support and the linked list of nodes for one frequent item."""
    __slots__ = ("support", "head", "tail")

    def __init__(self, support):
        self.support = support
        self.head = None
        self.tail = None

    def add_node(self, node):
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            self.tail.node_link = node
            self.tail = node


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


def _insert_ordered_items(root, ordered_items, count, header_table):
    """Insert one sorted transaction path into the FP-Tree and update node links."""
    current = root
    for item in ordered_items:
        if item in current.children:
            current.children[item].count += count
        else:
            new_node = FPNode(item=item, count=count, parent=current)
            current.children[item] = new_node
            header_table[item].add_node(new_node)
        current = current.children[item]


def build_fptree(patterns, min_sup_count, weighted=False):
    """Build an FP-Tree and Header Table in two passes over the patterns."""
    if not patterns:
        return None, {}

    # Pass 1: Count total support for every item
    item_counts = defaultdict(int)
    if weighted:
        for items, count in patterns:
            for item in items:
                item_counts[item] += count
    else:
        for items in patterns:
            for item in items:
                item_counts[item] += 1

    # Keep only frequent items and sort from highest support to lowest
    frequent_items = {
        item: cnt for item, cnt in item_counts.items() if cnt >= min_sup_count
    }
    if not frequent_items:
        return None, {}

    sorted_items = sorted(frequent_items, key=lambda item: (-frequent_items[item], item))
    item_rank = {item: rank for rank, item in enumerate(sorted_items)}
    header_table = {item: HeaderEntry(frequent_items[item]) for item in sorted_items}

    # Pass 2: Insert filtered and priority-sorted transactions into the tree
    root = FPNode()
    if weighted:
        for items, count in patterns:
            filtered = [item for item in items if item in item_rank]
            if filtered:
                filtered.sort(key=item_rank.__getitem__)
                _insert_ordered_items(root, filtered, count, header_table)
    else:
        for items in patterns:
            filtered = [item for item in items if item in item_rank]
            if filtered:
                filtered.sort(key=item_rank.__getitem__)
                _insert_ordered_items(root, filtered, 1, header_table)

    return root, header_table


def is_single_path(root):
    """Return True if the tree has no branching (every node has at most one child)."""
    current = root
    while len(current.children) == 1:
        current = next(iter(current.children.values()))
    return len(current.children) == 0


def extract_prefix_paths(head_node):
    """Follow node_link chains and walk up parent pointers to collect prefix paths."""
    prefix_paths = []
    node = head_node

    while node is not None:
        path = []
        parent = node.parent
        while parent is not None and parent.item is not None:
            path.append(parent.item)
            parent = parent.parent

        if path:
            path.reverse()
            prefix_paths.append((path, node.count))

        node = node.node_link

    return prefix_paths


def mine_tree(root, header_table, min_sup_count, prefix, frequent_itemsets):  # HOOK-F1 (3/6): add ", max_len=None"
    """Recursively mine frequent itemsets from an FP-Tree."""
    # Shortcut: if the tree is just one straight line, enumerate all combinations directly
    if is_single_path(root):
        # HOOK-F9 · Q: "debug single path" / "show when shortcut is used"
        #   Uncomment next line:
        # print("[single path] prefix =", prefix)
        path_nodes = []
        current = root
        while current.children:
            current = next(iter(current.children.values()))
            path_nodes.append(current)

        # HOOK-F1 (4/6) · Q: "max pattern length L" / "patterns up to length L"
        #   Single-path branch: REPLACE the next line with the 2 commented lines:
        for size in range(1, len(path_nodes) + 1):
        # limit = len(path_nodes) if max_len is None else max(0, max_len - len(prefix))
        # for size in range(1, limit + 1):
            for chosen in combinations(path_nodes, size):
                itemset = tuple(sorted(prefix + tuple(node.item for node in chosen)))
                support = min(node.count for node in chosen)
                frequent_itemsets[itemset] = support
        return

    # Process frequent items from lowest support to highest (bottom-up)
    items_ascending = sorted(header_table, key=lambda item: (header_table[item].support, item))

    for item in items_ascending:
        entry = header_table[item]
        new_prefix = prefix + (item,)
        # HOOK-F1 (5/6) · Q: "max pattern length L"
        #   Uncomment these 2 lines so longer prefixes are neither stored nor extended:
        # if max_len is not None and len(new_prefix) > max_len:
        #     continue
        frequent_itemsets[tuple(sorted(new_prefix))] = entry.support

        # Build the conditional pattern base and conditional FP-Tree for this item
        cond_patterns = extract_prefix_paths(entry.head)
        # HOOK-F4 · Q: "print conditional pattern bases" / "show conditional DB while mining"
        #   Uncomment next 2 lines:
        # if cond_patterns:
        #     print("[cond base]", new_prefix, "->", cond_patterns)
        # HOOK-F5 · Q: "return/store conditional pattern bases": create a dict in fpgrowth(),
        #   pass it down to mine_tree, then add: cond_bases[new_prefix] = cond_patterns
        if not cond_patterns:
            continue

        cond_root, cond_header = build_fptree(cond_patterns, min_sup_count, weighted=True)
        # HOOK-F6 · Q: "show conditional FP-tree / header table"
        #   Uncomment next 2 lines:
        # if cond_header:
        #     print("  [cond tree]", new_prefix, {k: v.support for k, v in cond_header.items()})
        if cond_header:
            # HOOK-F1 (6/6): REPLACE the next line with the commented line when max_len is added:
            mine_tree(cond_root, cond_header, min_sup_count, new_prefix, frequent_itemsets)
            # mine_tree(cond_root, cond_header, min_sup_count, new_prefix, frequent_itemsets, max_len)


def fpgrowth(transactions, min_sup):  # HOOK-F1 (1/6): add ", max_len=None"
    """Run FP-Growth on transactions and return {itemset_tuple: support_count}."""
    # HOOK-F10 · Q: "validate min_sup" / "reject invalid support value"
    #   Uncomment next 2 lines:
    # if not (0 < min_sup <= 1):
    #     raise ValueError("min_sup must be a fraction in (0, 1]")

    if not transactions:
        return {}

    # HOOK-F10 · Q: "minimum support is given as a COUNT, not a fraction"
    #   REPLACE the next line with the commented line below:
    min_sup_count = math.ceil(min_sup * len(transactions))
    # min_sup_count = int(min_sup) if min_sup > 1 else math.ceil(min_sup * len(transactions))

    root, header_table = build_fptree(transactions, min_sup_count, weighted=False)
    if not header_table:
        return {}

    frequent_itemsets = {}
    # HOOK-F1 (2/6): REPLACE the next line with the commented line when max_len is added:
    mine_tree(root, header_table, min_sup_count, (), frequent_itemsets)
    # mine_tree(root, header_table, min_sup_count, (), frequent_itemsets, max_len)

    # ==================== OUTPUT HOOKS (flat dict: {itemset: support}) ====================
    # HOOK-F2 · Q: "minimum pattern length L" / "only patterns of length >= L"
    #   Uncomment and set L:
    # frequent_itemsets = {p: c for p, c in frequent_itemsets.items() if len(p) >= L}

    # HOOK-F3 · Q: "only patterns containing item X" / "must include item 5"
    #   Uncomment and set x (change to "x not in p" to EXCLUDE item x):
    # frequent_itemsets = {p: c for p, c in frequent_itemsets.items() if x in p}

    # HOOK-F7 · Q: "print support as count and percentage" / "show support % per pattern"
    #   Uncomment these 4 lines:
    # n_total = len(transactions)
    # for p, c in sorted(frequent_itemsets.items()):
    #     print(p, "count:", c, "support: %.2f%%" % (c / n_total * 100))

    # HOOK-F8 · Q: "top N most frequent patterns" / "sort by support descending"
    #   Uncomment these 3 lines and set N:
    # top = sorted(frequent_itemsets.items(), key=lambda kv: (-kv[1], kv[0]))[:N]
    # for p, c in top:
    #     print(p, c)
    # ========================================================================================

    return frequent_itemsets


if __name__ == "__main__":
    DATASET = "data.dat"   # <-- EDIT: path to sir's dataset (.dat or .dat.gz)
    MIN_SUP = 0.4          # <-- EDIT: minimum support fraction
    txns = load_transactions(DATASET)
    print("transactions loaded:", len(txns))
    res = fpgrowth(txns, MIN_SUP)
    for itemset, support in sorted(res.items(), key=lambda kv: (-kv[1], kv[0])):
        print(itemset, support)
