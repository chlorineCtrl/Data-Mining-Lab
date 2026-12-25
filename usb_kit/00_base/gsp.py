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


# ----------------------------------------------------------------------
# Data loading
# ----------------------------------------------------------------------
def load_sequences(filepath):
    """
    Read a FIMI transaction file as sequences of single items.
    Example line: "1 2 5" -> sequence (1, 2, 5)
    """
    sequences = []
    opener = gzip.open if filepath.endswith(".gz") else open

    with opener(filepath, "rt", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if line:
                items = sorted(set(int(x) for x in line.split()))
                if items:
                    sequences.append(tuple(items))

    return sequences


# ----------------------------------------------------------------------
# GSP helpers
# ----------------------------------------------------------------------
def generate_candidates(previous, previous_set, k):
    """
    Join frequent (k-1)-sequences with the same (k-2)-prefix.
    Keep a candidate only if all its (k-1)-subsequences are frequent.
    """
    groups = defaultdict(list)
    for seq in previous:
        groups[seq[:-1]].append(seq)

    candidates = set()

    for group in groups.values():
        for left in group:
            for right in group:
                if left == right or left[-1] == right[-1]:
                    continue

                candidate = left + (right[-1],)

                # Apriori pruning: every (k-1)-subsequence must be frequent.
                ok = True
                for skip in range(k):
                    subseq = candidate[:skip] + candidate[skip + 1:]
                    if subseq not in previous_set:
                        ok = False
                        break

                if ok:
                    candidates.add(candidate)

    return list(candidates)


def count_support_single_scan(sequences, candidates):
    """
    Count support of all candidates while scanning the dataset ONCE.

    A candidate trie (nested Python dictionaries) lets one sequence
    update many candidates at the same time.
    """
    # Build trie: root -> {item -> child}, and "#" marks a candidate leaf.
    root = {}
    for candidate in candidates:
        node = root
        for item in candidate:
            node = node.setdefault(item, {})
        node["#"] = candidate

    counts = {candidate: 0 for candidate in candidates}

    def search(node, start, seq, matched):
        for i in range(start, len(seq)):
            item = seq[i]
            if item not in node:
                continue

            child = node[item]
            if "#" in child:
                candidate = child["#"]
                if candidate not in matched:
                    matched.add(candidate)
                    counts[candidate] += 1
            else:
                search(child, i + 1, seq, matched)

    # ONE pass over the dataset for this level.
    for seq in sequences:
        search(root, 0, seq, set())

    return counts


# ----------------------------------------------------------------------
# GSP algorithm
# ----------------------------------------------------------------------
def gsp(sequences, min_sup):
    """Return {frequent_sequence: support_count}."""
    if not sequences:
        return {}

    min_count = math.ceil(min_sup * len(sequences))

    # Level 1: count every single item.
    item_counts = defaultdict(int)
    for seq in sequences:
        for item in set(seq):
            item_counts[item] += 1

    frequent = {}
    current_level = []

    for item, count in item_counts.items():
        if count >= min_count:
            pattern = (item,)
            frequent[pattern] = count
            current_level.append(pattern)

    # Level k = 2, 3, ...
    k = 2
    while current_level:
        previous_set = set(current_level)
        candidates = generate_candidates(current_level, previous_set, k)

        if not candidates:
            break

        counts = count_support_single_scan(sequences, candidates)

        next_level = []
        for candidate in candidates:
            if counts[candidate] >= min_count:
                frequent[candidate] = counts[candidate]
                next_level.append(candidate)

        current_level = next_level
        k += 1

    return frequent


def brute_force(sequences, min_count):
    """Simple reference implementation used only for the small test."""
    support = defaultdict(set)

    for seq_id, seq in enumerate(sequences):
        # Generate every subsequence of this sequence.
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


def verify_correctness():
    # Textbook example from the previous assignments.
    seqs_5 = [
        (1, 2, 5),
        (2, 4),
        (2, 3),
        (1, 2, 4),
        (1, 3),
    ]
    result = gsp(seqs_5, 0.4)
    expected = {
        (1,): 3, (2,): 4, (3,): 2, (4,): 2,
        (1, 2): 2, (2, 4): 2,
    }
    assert result == expected, f"Expected {expected}, got {result}"

    # Small arbitrary-order example checked against brute force.
    ordered = [
        (1, 2, 3),
        (2, 1, 3),
        (1, 3, 2),
        (1, 2, 3),
        (3, 2, 1),
    ]
    for min_sup in (0.4, 0.6):
        min_count = math.ceil(min_sup * len(ordered))
        assert gsp(ordered, min_sup) == brute_force(ordered, min_count)

    print("GSP correctness check passed.")


# ----------------------------------------------------------------------
# Benchmarking and plots
# ----------------------------------------------------------------------
def benchmark(sequences, min_sup):
    min_count = math.ceil(min_sup * len(sequences))

    gc.collect()
    tracemalloc.start()
    start = time.perf_counter()

    result = gsp(sequences, min_sup)

    runtime = time.perf_counter() - start
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    max_length = max((len(seq) for seq in result), default=0)

    return {
        "min_sup_pct": round(min_sup * 100, 4),
        "min_sup_count": min_count,
        "sequences": len(result),
        "max_k": max_length,
        "runtime_s": round(runtime, 4),
        "peak_mem_mb": round(peak_bytes / (1024 * 1024), 4),
    }


def save_plots(results_by_dataset, plots_dir):
    if not HAS_MATPLOTLIB:
        print("Matplotlib not installed; skipping plots.")
        return

    os.makedirs(plots_dir, exist_ok=True)

    for name, rows in results_by_dataset.items():
        supports = [r["min_sup_pct"] for r in rows]
        times = [r["runtime_s"] for r in rows]
        memories = [r["peak_mem_mb"] for r in rows]

        plt.figure(figsize=(7, 4.5))
        plt.plot(supports, times, marker="o", linewidth=2)
        plt.title(f"GSP - {name}: Runtime vs Min Support")
        plt.xlabel("Min Support (%)")
        plt.ylabel("Runtime (s)")
        plt.grid(True, linestyle="--", alpha=0.6)
        plt.tight_layout()
        plt.savefig(os.path.join(plots_dir, f"{name}_runtime.png"), dpi=200)
        plt.close()

        plt.figure(figsize=(7, 4.5))
        plt.plot(supports, memories, marker="s", color="tab:red", linewidth=2)
        plt.title(f"GSP - {name}: Memory vs Min Support")
        plt.xlabel("Min Support (%)")
        plt.ylabel("Peak Memory (MB)")
        plt.grid(True, linestyle="--", alpha=0.6)
        plt.tight_layout()
        plt.savefig(os.path.join(plots_dir, f"{name}_memory.png"), dpi=200)
        plt.close()

    fig, axes = plt.subplots(2, 4, figsize=(18, 8))

    for idx, (name, rows) in enumerate(results_by_dataset.items()):
        if idx >= 4:
            break

        supports = [r["min_sup_pct"] for r in rows]
        times = [r["runtime_s"] for r in rows]
        memories = [r["peak_mem_mb"] for r in rows]

        axes[0][idx].plot(supports, times, marker="o")
        axes[0][idx].set_title(f"{name} (Runtime)")
        axes[0][idx].set_xlabel("Min Support (%)")
        axes[0][idx].set_ylabel("Runtime (s)")
        axes[0][idx].grid(True, linestyle="--", alpha=0.5)

        axes[1][idx].plot(supports, memories, marker="s", color="tab:red")
        axes[1][idx].set_title(f"{name} (Memory)")
        axes[1][idx].set_xlabel("Min Support (%)")
        axes[1][idx].set_ylabel("Memory (MB)")
        axes[1][idx].grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "combined_comparison.png"), dpi=200)
    plt.close()


def run_benchmarks(base_dir):
    datasets = [
        ("mushroom", "Dense", "mushroom.dat", [0.30, 0.40, 0.50, 0.60, 0.70, 0.80]),
        ("chess", "Dense", "chess.dat", [0.70, 0.75, 0.80, 0.85, 0.90]),
        ("retail", "Sparse", "retail.dat", [0.005, 0.010, 0.015, 0.020, 0.030]),
        ("T10I4D100K", "Sparse", "T10I4D100K.dat", [0.005, 0.0075, 0.010, 0.015, 0.020]),
    ]

    csv_rows = []
    results_by_dataset = {}

    for name, kind, filename, thresholds in datasets:
        path = os.path.join(base_dir, "datasets", filename)
        if not os.path.exists(path):
            path += ".gz"

        sequences = load_sequences(path)
        results_by_dataset[name] = []

        print(f"\n[{kind}] {name} ({len(sequences):,} sequences)")
        print(f"{'MinSup(%)':>10} | {'Count':>8} | {'Sequences':>10} | {'Max len':>7} | {'Time(s)':>9} | {'Memory(MB)':>10}")
        print("-" * 70)

        for min_sup in thresholds:
            metrics = benchmark(sequences, min_sup)
            results_by_dataset[name].append(metrics)
            csv_rows.append({"dataset": name, **metrics})

            print(
                f"{metrics['min_sup_pct']:>9.2f}% | "
                f"{metrics['min_sup_count']:>8} | "
                f"{metrics['sequences']:>10} | "
                f"{metrics['max_k']:>7} | "
                f"{metrics['runtime_s']:>8.4f}s | "
                f"{metrics['peak_mem_mb']:>10.4f}"
            )

    csv_path = os.path.join(base_dir, "gsp_results.csv")
    fields = ["dataset", "min_sup_pct", "min_sup_count", "sequences", "max_k", "runtime_s", "peak_mem_mb"]

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(csv_rows)

    save_plots(results_by_dataset, os.path.join(base_dir, "plots"))
    print(f"\nSaved results to {csv_path} and plots to plots/.")


if __name__ == "__main__":
    verify_correctness()
    run_benchmarks(os.path.dirname(os.path.abspath(__file__)))
