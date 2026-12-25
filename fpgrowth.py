import csv
import gc
import gzip
import math
import os
import platform
import time
import tracemalloc
from collections import defaultdict
from itertools import combinations

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.image as mpimg
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False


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


def mine_tree(root, header_table, min_sup_count, prefix, frequent_itemsets):
    """Recursively mine frequent itemsets from an FP-Tree."""
    # Shortcut: if the tree is just one straight line, enumerate all combinations directly
    if is_single_path(root):
        path_nodes = []
        current = root
        while current.children:
            current = next(iter(current.children.values()))
            path_nodes.append(current)

        for size in range(1, len(path_nodes) + 1):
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
        frequent_itemsets[tuple(sorted(new_prefix))] = entry.support

        # Build the conditional pattern base and conditional FP-Tree for this item
        cond_patterns = extract_prefix_paths(entry.head)
        if not cond_patterns:
            continue

        cond_root, cond_header = build_fptree(cond_patterns, min_sup_count, weighted=True)
        if cond_header:
            mine_tree(cond_root, cond_header, min_sup_count, new_prefix, frequent_itemsets)


def fpgrowth(transactions, min_sup):
    """Run FP-Growth on transactions and return {itemset_tuple: support_count}."""
    if not transactions:
        return {}

    min_sup_count = math.ceil(min_sup * len(transactions))
    root, header_table = build_fptree(transactions, min_sup_count, weighted=False)
    if not header_table:
        return {}

    frequent_itemsets = {}
    mine_tree(root, header_table, min_sup_count, (), frequent_itemsets)
    return frequent_itemsets


def verify_correctness():
    """Verify FP-Growth output on standard textbook toy datasets."""
    txns_5 = [
        (1, 2, 5),
        (2, 4),
        (2, 3),
        (1, 2, 4),
        (1, 3),
    ]
    res_5 = fpgrowth(txns_5, min_sup=0.4)
    expected_5 = {(1,): 3, (2,): 4, (3,): 2, (4,): 2, (1, 2): 2, (2, 4): 2}
    assert res_5 == expected_5, f"5-txn mismatch: {res_5}"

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
    res_9 = fpgrowth(txns_9, min_sup=2 / 9)
    assert len(res_9) == 13, f"Expected 13 itemsets, got {len(res_9)}"
    assert res_9[(1, 2, 3)] == 2
    assert res_9[(1, 2, 5)] == 2
    print("Sample dataset verification passed (5-txn: 6 itemsets, 9-txn: 13 itemsets).")


def benchmark_threshold(transactions, min_sup):
    """Measure isolated runtime (s) and peak memory (MB) for one support threshold."""
    min_sup_count = math.ceil(min_sup * len(transactions))

    gc.collect()
    tracemalloc.start()
    t0 = time.perf_counter()

    frequent_itemsets = fpgrowth(transactions, min_sup)

    elapsed = time.perf_counter() - t0
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    max_k = max((len(itemset) for itemset in frequent_itemsets), default=0)
    return {
        "min_sup_pct": round(min_sup * 100, 4),
        "min_sup_count": min_sup_count,
        "itemsets": len(frequent_itemsets),
        "max_k": max_k,
        "runtime_s": round(elapsed, 4),
        "peak_mem_mb": round(peak_bytes / (1024 * 1024), 4),
    }


def load_apriori_results(csv_path):
    """Load Apriori benchmark CSV keyed by (dataset, min_sup_pct)."""
    apriori_lookup = {}
    if not os.path.exists(csv_path):
        return apriori_lookup

    with open(csv_path, "r", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            key = (row["dataset"], round(float(row["min_sup_pct"]), 4))
            apriori_lookup[key] = {
                "itemsets": int(row["itemsets"]),
                "max_k": int(row["max_k"]),
                "runtime_s": float(row["runtime_s"]),
                "peak_mem_mb": float(row["peak_mem_mb"]),
            }
    return apriori_lookup


def save_comparison_plots(fp_by_ds, ap_lookup, plots_dir="plots"):
    """Generate per-dataset and combined Apriori vs. FP-Growth comparison plots."""
    if not HAS_MATPLOTLIB:
        print("Matplotlib not installed; skipping plots.")
        return

    os.makedirs(plots_dir, exist_ok=True)
    datasets = list(fp_by_ds.keys())

    for ds_name in datasets:
        rows = fp_by_ds[ds_name]
        if not rows:
            continue

        sups = [r["min_sup_pct"] for r in rows]
        fp_times = [r["runtime_s"] for r in rows]
        fp_mems = [r["peak_mem_mb"] for r in rows]
        ap_times = [ap_lookup[(ds_name, round(r["min_sup_pct"], 4))]["runtime_s"] for r in rows]
        ap_mems = [ap_lookup[(ds_name, round(r["min_sup_pct"], 4))]["peak_mem_mb"] for r in rows]

        # Runtime comparison chart
        fig, ax = plt.subplots(figsize=(7, 4.8), dpi=220)
        ax.plot(sups, ap_times, marker="s", color="#d62728", linewidth=2, label="Apriori (Trie)")
        ax.plot(sups, fp_times, marker="o", color="#1f77b4", linewidth=2, label="FP-Growth")
        ax.set_title(f"{ds_name} - Runtime Comparison", fontsize=13, fontweight="bold")
        ax.set_xlabel("Min Support (%)")
        ax.set_ylabel("Runtime (s)")
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(plots_dir, f"{ds_name}_runtime_comparison.png"))
        plt.close(fig)

        # Memory comparison chart
        fig, ax = plt.subplots(figsize=(7, 4.8), dpi=220)
        ax.plot(sups, ap_mems, marker="s", color="#d62728", linewidth=2, label="Apriori (Trie)")
        ax.plot(sups, fp_mems, marker="o", color="#1f77b4", linewidth=2, label="FP-Growth")
        ax.set_title(f"{ds_name} - Peak Memory Comparison", fontsize=13, fontweight="bold")
        ax.set_xlabel("Min Support (%)")
        ax.set_ylabel("Peak Memory (MB)")
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(plots_dir, f"{ds_name}_memory_comparison.png"))
        plt.close(fig)

    # Combined 2x2 runtime figure
    fig, axes = plt.subplots(2, 2, figsize=(13, 9), dpi=220)
    for idx, ds_name in enumerate(datasets[:4]):
        ax = axes[idx // 2, idx % 2]
        rows = fp_by_ds[ds_name]
        sups = [r["min_sup_pct"] for r in rows]
        fp_times = [r["runtime_s"] for r in rows]
        ap_times = [ap_lookup[(ds_name, round(r["min_sup_pct"], 4))]["runtime_s"] for r in rows]

        ax.plot(sups, ap_times, marker="s", color="#d62728", linewidth=2, label="Apriori (Trie)")
        ax.plot(sups, fp_times, marker="o", color="#1f77b4", linewidth=2, label="FP-Growth")
        ax.set_title(f"({chr(97 + idx)}) {ds_name}", fontsize=12, fontweight="bold")
        ax.set_xlabel("Min Support (%)")
        ax.set_ylabel("Runtime (s)")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend()

    fig.suptitle("Runtime Comparison: Apriori vs. FP-Growth", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(plots_dir, "combined_runtime_comparison.png"))
    plt.close(fig)

    # Combined 2x2 memory figure
    fig, axes = plt.subplots(2, 2, figsize=(13, 9), dpi=220)
    for idx, ds_name in enumerate(datasets[:4]):
        ax = axes[idx // 2, idx % 2]
        rows = fp_by_ds[ds_name]
        sups = [r["min_sup_pct"] for r in rows]
        fp_mems = [r["peak_mem_mb"] for r in rows]
        ap_mems = [ap_lookup[(ds_name, round(r["min_sup_pct"], 4))]["peak_mem_mb"] for r in rows]

        ax.plot(sups, ap_mems, marker="s", color="#d62728", linewidth=2, label="Apriori (Trie)")
        ax.plot(sups, fp_mems, marker="o", color="#1f77b4", linewidth=2, label="FP-Growth")
        ax.set_title(f"({chr(97 + idx)}) {ds_name}", fontsize=12, fontweight="bold")
        ax.set_xlabel("Min Support (%)")
        ax.set_ylabel("Peak Memory (MB)")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend()

    fig.suptitle("Peak Memory Comparison: Apriori vs. FP-Growth", fontsize=14, fontweight="bold")
    fig.tight_layout()
    fig.savefig(os.path.join(plots_dir, "combined_memory_comparison.png"))
    plt.close(fig)


def run_benchmarks(base_dir="."):
    """Benchmark FP-Growth on 2 dense and 2 sparse datasets and compare against Apriori."""
    datasets = [
        ("mushroom", "Dense", "mushroom.dat", [0.30, 0.40, 0.50, 0.60, 0.70, 0.80]),
        ("chess", "Dense", "chess.dat", [0.70, 0.75, 0.80, 0.85, 0.90]),
        ("retail", "Sparse", "retail.dat", [0.005, 0.010, 0.015, 0.020, 0.030]),
        ("T10I4D100K", "Sparse", "T10I4D100K.dat", [0.005, 0.0075, 0.010, 0.015, 0.020]),
    ]

    ap_csv = os.path.join(base_dir, "apriori_results.csv")
    ap_lookup = load_apriori_results(ap_csv)

    csv_rows = []
    fp_by_ds = {}

    for name, kind, filename, thresholds in datasets:
        path = os.path.join(base_dir, "datasets", filename)
        if not os.path.exists(path) and os.path.exists(path + ".gz"):
            path += ".gz"

        txns = load_transactions(path)
        print(f"\n[{kind}] {name} ({len(txns):,} transactions)")
        print(f"{'MinSup(%)':>10} | {'Count':>7} | {'Itemsets':>9} | {'max_k':>5} | {'FP Time':>9} | {'Ap Time':>9} | {'FP Mem':>9} | {'Ap Mem':>9}")
        print("-" * 82)

        fp_by_ds[name] = []
        for sup in thresholds:
            metrics = benchmark_threshold(txns, sup)
            fp_by_ds[name].append(metrics)
            csv_rows.append({"dataset": name, **metrics})

            ap_ref = ap_lookup.get((name, round(metrics["min_sup_pct"], 4)))
            if ap_ref:
                assert metrics["itemsets"] == ap_ref["itemsets"], (
                    f"Itemset count mismatch on {name} {sup}: FP={metrics['itemsets']} vs Ap={ap_ref['itemsets']}"
                )
                assert metrics["max_k"] == ap_ref["max_k"], (
                    f"max_k mismatch on {name} {sup}: FP={metrics['max_k']} vs Ap={ap_ref['max_k']}"
                )
                ap_t = f"{ap_ref['runtime_s']:>8.4f}s"
                ap_m = f"{ap_ref['peak_mem_mb']:>8.2f}"
            else:
                ap_t = f"{'N/A':>9}"
                ap_m = f"{'N/A':>9}"

            print(
                f"{metrics['min_sup_pct']:>9.2f}% | "
                f"{metrics['min_sup_count']:>7} | "
                f"{metrics['itemsets']:>9} | "
                f"{metrics['max_k']:>5} | "
                f"{metrics['runtime_s']:>8.4f}s | "
                f"{ap_t} | "
                f"{metrics['peak_mem_mb']:>8.2f} | "
                f"{ap_m}"
            )

    fp_csv = os.path.join(base_dir, "fpgrowth_results.csv")
    fields = ["dataset", "min_sup_pct", "min_sup_count", "itemsets", "max_k", "runtime_s", "peak_mem_mb"]
    with open(fp_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(csv_rows)

    if ap_lookup:
        plots_dir = os.path.join(base_dir, "plots")
        save_comparison_plots(fp_by_ds, ap_lookup, plots_dir)
        create_pdf_report(base_dir)

    print(f"\nSaved FP-Growth results to {fp_csv} and comparison plots to plots/.")


def create_pdf_report(base_dir=".", pdf_filename="md_abir_hasan_fuad___10068.pdf"):
    """Build a 2-page PDF: Page 1 = charts, Page 2 = results table + takeaways."""
    if not HAS_MATPLOTLIB:
        return

    fp_csv = os.path.join(base_dir, "fpgrowth_results.csv")
    ap_csv = os.path.join(base_dir, "apriori_results.csv")
    if not (os.path.exists(fp_csv) and os.path.exists(ap_csv)):
        return

    results = []
    with open(fp_csv, "r", encoding="utf-8") as f_fp, open(ap_csv, "r", encoding="utf-8") as f_ap:
        for fp, ap in zip(csv.DictReader(f_fp), csv.DictReader(f_ap)):
            fp_t = float(fp["runtime_s"])
            ap_t = float(ap["runtime_s"])
            fp_m = float(fp["peak_mem_mb"])
            ap_m = float(ap["peak_mem_mb"])
            results.append({
                "dataset": fp["dataset"],
                "min_sup_pct": float(fp["min_sup_pct"]),
                "min_sup_count": int(fp["min_sup_count"]),
                "itemsets": int(fp["itemsets"]),
                "max_k": int(fp["max_k"]),
                "fp_time": fp_t,
                "ap_time": ap_t,
                "speedup": ap_t / fp_t if fp_t > 0 else 0.0,
                "fp_mem": fp_m,
                "ap_mem": ap_m,
                "mem_ratio": ap_m / fp_m if fp_m > 0 else 0.0,
            })

    lookup = {(r["dataset"], r["min_sup_pct"]): r for r in results}
    chess_70 = lookup[("chess", 70.0)]
    chess_90 = lookup[("chess", 90.0)]
    mush_30 = lookup[("mushroom", 30.0)]
    mush_80 = lookup[("mushroom", 80.0)]
    retail_05 = lookup[("retail", 0.5)]
    retail_30 = lookup[("retail", 3.0)]
    t10_05 = lookup[("T10I4D100K", 0.5)]
    t10_20 = lookup[("T10I4D100K", 2.0)]

    py_ver = platform.python_version()
    plots_dir = os.path.join(base_dir, "plots")
    pdf_path = os.path.join(base_dir, pdf_filename)

    with PdfPages(pdf_path) as pdf:
        # ── PAGE 1: Both comparison charts side by side ──────────────────────
        fig = plt.figure(figsize=(8.5, 11), dpi=300)
        fig.patch.set_facecolor("#ffffff")

        # Header
        fig.text(0.5, 0.965, "FP-Growth vs. Apriori (Trie): Performance Comparison",
                 ha="center", va="center", fontsize=16, fontweight="bold", color="#1a202c")
        fig.text(0.5, 0.945, "Execution Time & Peak Memory vs. Minimum Support | Md. Abir Hasan Fuad | Roll: 10068",
                 ha="center", va="center", fontsize=9, fontstyle="italic", color="#4a5568")

        ax_div = fig.add_axes([0.06, 0.933, 0.88, 0.0015])
        ax_div.axhline(0, color="#2b6cb0", linewidth=1.8)
        ax_div.axis("off")

        # Runtime 2x2 chart (top half)
        fig.text(0.5, 0.918, "1.  Execution Time vs. Minimum Support",
                 ha="center", fontsize=12, fontweight="bold", color="#1a202c")
        runtime_img = mpimg.imread(os.path.join(plots_dir, "combined_runtime_comparison.png"))
        ax_r = fig.add_axes([0.05, 0.515, 0.90, 0.39])
        ax_r.imshow(runtime_img)
        ax_r.axis("off")

        # Runtime key observations (narrow strip)
        rt_obs = (
            f"Dense:  chess 70% → FP {chess_70['fp_time']:.3f}s vs. Ap {chess_70['ap_time']:.2f}s  ({chess_70['speedup']:.0f}x faster)  |  "
            f"mushroom 30% → FP {mush_30['fp_time']:.3f}s vs. Ap {mush_30['ap_time']:.2f}s  ({mush_30['speedup']:.0f}x faster)\n"
            f"Sparse:  retail 0.5% → FP {retail_05['fp_time']:.3f}s vs. Ap {retail_05['ap_time']:.3f}s  |  "
            f"T10I4D100K 0.5% → FP {t10_05['fp_time']:.2f}s vs. Ap {t10_05['ap_time']:.2f}s  (Apriori faster on large sparse data)"
        )
        fig.text(0.5, 0.504, rt_obs, ha="center", fontsize=7.6, color="#2d3748", linespacing=1.45)

        # Thin divider between sections
        ax_mid = fig.add_axes([0.06, 0.491, 0.88, 0.001])
        ax_mid.axhline(0, color="#cbd5e0", linewidth=1)
        ax_mid.axis("off")

        # Memory 2x2 chart (bottom half)
        fig.text(0.5, 0.479, "2.  Peak Memory vs. Minimum Support",
                 ha="center", fontsize=12, fontweight="bold", color="#1a202c")
        mem_img = mpimg.imread(os.path.join(plots_dir, "combined_memory_comparison.png"))
        ax_m = fig.add_axes([0.05, 0.075, 0.90, 0.39])
        ax_m.imshow(mem_img)
        ax_m.axis("off")

        # Memory key observations
        mem_obs = (
            f"Dense:  chess 70% → FP {chess_70['fp_mem']:.2f} MB vs. Ap {chess_70['ap_mem']:.2f} MB  ({chess_70['mem_ratio']:.1f}x less)  |  "
            f"mushroom 30% → FP {mush_30['fp_mem']:.2f} MB vs. Ap {mush_30['ap_mem']:.2f} MB  ({mush_30['mem_ratio']:.1f}x less)\n"
            f"Sparse:  retail 0.5% → FP {retail_05['fp_mem']:.2f} MB vs. Ap {retail_05['ap_mem']:.2f} MB  |  "
            f"T10I4D100K 0.5% → FP {t10_05['fp_mem']:.2f} MB vs. Ap {t10_05['ap_mem']:.2f} MB  (Apriori uses less memory on large sparse data)"
        )
        fig.text(0.5, 0.064, mem_obs, ha="center", fontsize=7.6, color="#2d3748", linespacing=1.45)

        fig.text(0.5, 0.018, "Page 1 of 2 | FP-Growth vs. Apriori | Python " + py_ver,
                 ha="center", fontsize=7.5, color="#a0aec0")
        pdf.savefig(fig)
        plt.close(fig)

        # ── PAGE 2: Results table + key takeaways ───────────────────────────
        fig = plt.figure(figsize=(8.5, 11), dpi=300)
        fig.patch.set_facecolor("#ffffff")

        fig.text(0.5, 0.965, "Benchmark Results & Key Takeaways",
                 ha="center", va="center", fontsize=15, fontweight="bold", color="#1a202c")
        ax_div2 = fig.add_axes([0.06, 0.953, 0.88, 0.0015])
        ax_div2.axhline(0, color="#2b6cb0", linewidth=1.8)
        ax_div2.axis("off")

        # Full results table with speedup and memory ratio columns
        fig.text(0.06, 0.937, "Full Benchmark Data  (time.perf_counter · tracemalloc · gc.collect before each run)",
                 fontsize=8.5, color="#4a5568", va="top")

        hdrs = ["Dataset", "MinSup", "Items", "max_k",
                "FP Time", "Ap Time", "Speedup",
                "FP Mem", "Ap Mem", "Ap/FP"]
        tbl_rows = [hdrs]
        for r in results:
            tbl_rows.append([
                r["dataset"],
                f"{r['min_sup_pct']:.2f}%",
                f"{r['itemsets']:,}",
                str(r["max_k"]),
                f"{r['fp_time']:.4f}s",
                f"{r['ap_time']:.4f}s",
                f"{r['speedup']:.1f}x",
                f"{r['fp_mem']:.2f}",
                f"{r['ap_mem']:.2f}",
                f"{r['mem_ratio']:.1f}x",
            ])

        ax_t = fig.add_axes([0.04, 0.42, 0.92, 0.50])
        ax_t.axis("off")
        tbl = ax_t.table(cellText=tbl_rows, loc="center", cellLoc="center")
        tbl.auto_set_font_size(False)
        tbl.set_fontsize(7.5)
        tbl.scale(1.0, 1.32)
        for col in range(len(hdrs)):
            c = tbl[(0, col)]
            c.set_facecolor("#2b6cb0")
            c.set_text_props(color="white", weight="bold")
        for row in range(1, len(tbl_rows)):
            bg = "#f0f4ff" if tbl_rows[row][0] in ("mushroom", "chess") else "#fff8f0"
            alt = "#e8eeff" if tbl_rows[row][0] in ("mushroom", "chess") else "#fff0e0"
            for col in range(len(hdrs)):
                tbl[(row, col)].set_facecolor(bg if row % 2 == 1 else alt)

        # Legend for row colors
        fig.text(0.06, 0.414, "■ Blue rows = dense datasets (mushroom, chess)   ■ Orange rows = sparse datasets (retail, T10I4D100K)",
                 fontsize=7.2, color="#4a5568")

        # Key Takeaways box
        ax_box = fig.add_axes([0.06, 0.10, 0.88, 0.295])
        ax_box.set_facecolor("#f7fafc")
        for s in ax_box.spines.values():
            s.set_color("#cbd5e0")
        ax_box.set_xticks([])
        ax_box.set_yticks([])
        ax_box.text(0.03, 0.95, "KEY TAKEAWAYS", fontsize=9.5, fontweight="bold", color="#2b6cb0", va="top")

        takeaways = (
            "Execution Time vs. MinSup\n"
            f"  • Dense data — FP-Growth wins decisively: up to {chess_70['speedup']:.0f}x faster on chess (70%) and {mush_30['speedup']:.0f}x faster on mushroom (30%).\n"
            "    As MinSup drops, Apriori's candidate-Trie traversal explodes; FP-Growth scales smoothly via 2-scan prefix compression.\n"
            f"  • Sparse data — Apriori is faster on T10I4D100K at all thresholds ({t10_05['ap_time']:.2f}s–{t10_20['ap_time']:.2f}s vs. {t10_05['fp_time']:.2f}s–{t10_20['fp_time']:.2f}s).\n"
            "    With short patterns (max_k ≤ 5) and few survivors, the Trie prunes quickly without building a heavy tree.\n\n"
            "Peak Memory vs. MinSup\n"
            f"  • Dense data — FP-Growth uses {mush_30['mem_ratio']:.1f}x less memory on mushroom (30%) and {chess_70['mem_ratio']:.1f}x less on chess (70%).\n"
            "    Sorting items by descending frequency causes dense transactions to share long common prefixes in the FP-Tree,\n"
            "    whereas Apriori must materialise all frequent k-paths in the Trie across every level.\n"
            f"  • Sparse data — Apriori uses less memory: {t10_05['ap_mem']:.2f} MB vs. {t10_05['fp_mem']:.2f} MB on T10I4D100K (0.5%).\n"
            "    Sparse transactions share almost no prefixes, so FP-Growth branches into many unique FPNode objects.\n\n"
            "Selection Guide\n"
            "  ✔ FP-Growth:  dense data, low MinSup, deep patterns, or I/O-limited environments (only 2 database scans).\n"
            "  ✔ Apriori:   highly sparse data at moderate-to-high MinSup, or when memory is tighter than runtime."
        )
        ax_box.text(0.03, 0.82, takeaways, fontsize=7.9, color="#2d3748", va="top", linespacing=1.42)

        fig.text(0.5, 0.045, "✓ Both algorithms produced identical frequent itemset counts and max_k at every threshold.",
                 ha="center", fontsize=8, color="#2b6cb0")
        fig.text(0.5, 0.018, "Page 2 of 2 | FP-Growth vs. Apriori | Datasets: mushroom · chess · retail · T10I4D100K",
                 ha="center", fontsize=7.5, color="#a0aec0")
        pdf.savefig(fig)
        plt.close(fig)

    print(f"Report saved to {pdf_path} successfully.")


if __name__ == "__main__":
    verify_correctness()
    script_dir = os.path.dirname(os.path.abspath(__file__))
    run_benchmarks(script_dir)
