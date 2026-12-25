import csv
import gc
import gzip
import math
import os
import time
import tracemalloc
from collections import defaultdict

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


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


def apriori_trie(transactions, min_sup):
    """Run Trie-based Apriori and return frequent itemsets grouped by length k."""
    if not transactions:
        return {"itemsets_by_k": {}, "total_frequent": 0, "max_k": 0, "min_sup_count": 0}

    min_sup_count = math.ceil(min_sup * len(transactions))
    trie = AprioriTrie()
    itemsets_by_k = {}

    if trie.build_level_1(transactions, min_sup_count) == 0:
        return {"itemsets_by_k": {}, "total_frequent": 0, "max_k": 0, "min_sup_count": min_sup_count}

    itemsets_by_k[1] = trie.collect_frequent_itemsets(1)
    active_txns = filter_transactions(transactions, set(trie.root.children.keys()))

    k = 2
    while True:
        if trie.generate_candidates(k) == 0:
            break
        trie.count_support_single_scan(active_txns, k)
        if trie.prune_trie(k, min_sup_count) == 0:
            break
        itemsets_by_k[k] = trie.collect_frequent_itemsets(k)
        k += 1

    total_frequent = sum(len(items) for items in itemsets_by_k.values())
    max_k = max(itemsets_by_k) if itemsets_by_k else 0
    return {
        "itemsets_by_k": itemsets_by_k,
        "total_frequent": total_frequent,
        "max_k": max_k,
        "min_sup_count": min_sup_count,
    }


def verify_correctness():
    """Verify Trie-based Apriori on standard textbook toy datasets."""
    txns_5 = [
        (1, 2, 5),
        (2, 4),
        (2, 3),
        (1, 2, 4),
        (1, 3),
    ]
    res_5 = apriori_trie(txns_5, min_sup=0.4)
    assert dict(res_5["itemsets_by_k"][1]) == {(1,): 3, (2,): 4, (3,): 2, (4,): 2}
    assert dict(res_5["itemsets_by_k"][2]) == {(1, 2): 2, (2, 4): 2}
    assert res_5["total_frequent"] == 6

    txns_9 = [
        (1, 2, 5),
        (2, 4),
        (2, 3),
        (1, 2, 4),
        (1, 3),
        (2, 3),
        (1, 3),
        (1, 2, 3, 5),
        (1, 2, 3),
    ]
    res_9 = apriori_trie(txns_9, min_sup=2 / 9)
    assert len(res_9["itemsets_by_k"][1]) == 5
    assert len(res_9["itemsets_by_k"][2]) == 6
    assert set(dict(res_9["itemsets_by_k"][3])) == {(1, 2, 3), (1, 2, 5)}
    assert res_9["total_frequent"] == 13
    print("Sample dataset verification passed (5-txn: 6 itemsets, 9-txn: 13 itemsets).")


def benchmark_threshold(transactions, min_sup):
    """Measure isolated runtime (s) and peak memory (MB) for one support threshold."""
    gc.collect()
    tracemalloc.start()
    t0 = time.perf_counter()

    res = apriori_trie(transactions, min_sup)

    elapsed = time.perf_counter() - t0
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "min_sup_pct": round(min_sup * 100, 4),
        "min_sup_count": res["min_sup_count"],
        "itemsets": res["total_frequent"],
        "max_k": res["max_k"],
        "runtime_s": round(elapsed, 4),
        "peak_mem_mb": round(peak_bytes / (1024 * 1024), 4),
    }


def save_plots(results_by_ds, plots_dir="plots"):
    """Save runtime and peak memory plots for Trie-based Apriori."""
    if not HAS_MATPLOTLIB:
        print("Matplotlib not installed; skipping plots.")
        return

    os.makedirs(plots_dir, exist_ok=True)

    for ds_name, rows in results_by_ds.items():
        if not rows:
            continue
        sups = [r["min_sup_pct"] for r in rows]
        times = [r["runtime_s"] for r in rows]
        mems = [r["peak_mem_mb"] for r in rows]

        plt.figure(figsize=(7, 4.5))
        plt.plot(sups, times, marker="o", linewidth=2)
        plt.title(f"{ds_name} - Runtime vs Min Support")
        plt.xlabel("Min Support (%)")
        plt.ylabel("Runtime (s)")
        plt.grid(True, linestyle="--", alpha=0.6)
        plt.tight_layout()
        plt.savefig(os.path.join(plots_dir, f"{ds_name}_runtime.png"), dpi=200)
        plt.close()

        plt.figure(figsize=(7, 4.5))
        plt.plot(sups, mems, marker="s", color="tab:red", linewidth=2)
        plt.title(f"{ds_name} - Peak Memory vs Min Support")
        plt.xlabel("Min Support (%)")
        plt.ylabel("Peak Memory (MB)")
        plt.grid(True, linestyle="--", alpha=0.6)
        plt.tight_layout()
        plt.savefig(os.path.join(plots_dir, f"{ds_name}_memory.png"), dpi=200)
        plt.close()


def run_benchmarks(base_dir="."):
    """Benchmark Trie-based Apriori across 2 dense and 2 sparse datasets."""
    datasets = [
        ("mushroom", "Dense", "mushroom.dat", [0.30, 0.40, 0.50, 0.60, 0.70, 0.80]),
        ("chess", "Dense", "chess.dat", [0.70, 0.75, 0.80, 0.85, 0.90]),
        ("retail", "Sparse", "retail.dat", [0.005, 0.010, 0.015, 0.020, 0.030]),
        ("T10I4D100K", "Sparse", "T10I4D100K.dat", [0.005, 0.0075, 0.010, 0.015, 0.020]),
    ]

    csv_rows = []
    results_by_ds = {}

    for name, kind, filename, thresholds in datasets:
        path = os.path.join(base_dir, "datasets", filename)
        if not os.path.exists(path) and os.path.exists(path + ".gz"):
            path += ".gz"

        txns = load_transactions(path)
        print(f"\n[{kind}] {name} ({len(txns):,} transactions)")
        print(f"{'MinSup (%)':>10} | {'Count':>8} | {'Itemsets':>10} | {'Max k':>6} | {'Time (s)':>10} | {'Memory (MB)':>11}")
        print("-" * 68)

        results_by_ds[name] = []
        for sup in thresholds:
            metrics = benchmark_threshold(txns, sup)
            results_by_ds[name].append(metrics)
            csv_rows.append({"dataset": name, **metrics})

            print(
                f"{metrics['min_sup_pct']:>9.2f}% | "
                f"{metrics['min_sup_count']:>8} | "
                f"{metrics['itemsets']:>10} | "
                f"{metrics['max_k']:>6} | "
                f"{metrics['runtime_s']:>9.4f}s | "
                f"{metrics['peak_mem_mb']:>10.4f}"
            )

    csv_path = os.path.join(base_dir, "apriori_results.csv")
    fields = ["dataset", "min_sup_pct", "min_sup_count", "itemsets", "max_k", "runtime_s", "peak_mem_mb"]
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(csv_rows)

    save_plots(results_by_ds, os.path.join(base_dir, "plots"))
    print(f"\nDone. Saved results to {csv_path} and plots to plots/.")


if __name__ == "__main__":
    verify_correctness()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    run_benchmarks(script_dir)
