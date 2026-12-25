"""
CSE 906 Midterm 2 — EXAM COPY of gsp.py (stripped, stdlib only).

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
#   HOOK-G1  max sequence length / sequences up to L ...... gsp signature + while loop
#   HOOK-G2  minimum sequence length ...................... output hooks before return
#   HOOK-G3  only sequences containing item X ............. output hooks before return
#   HOOK-G4  print support count and percentage ........... output hooks before return
#   HOOK-G5  debug: print candidates / candidate counts ... inside gsp level loop
#   HOOK-G6  debug: matched sequence for a candidate ...... count_support_single_scan search
#   HOOK-G7  preserve sequence order / repeated items ..... load_sequences line
#   HOOK-G8  allow repeated adjacent items like (1,1) ..... generate_candidates
#   HOOK-G10 top-N / sort by support ...................... output hooks before return
#   HOOK-G11 validate min_sup / support given as count .... top of gsp

import gzip
import math
from collections import defaultdict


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
                # HOOK-G7 · Q: "sequence order matters" / "preserve order" / "repeated items allowed"
                #   The next line SORTS + DEDUPS each line (destroys order/repeats).
                #   If the question needs true sequence order/repeats, REPLACE the next line with:
                # items = tuple(int(x) for x in line.split())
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
                # HOOK-G8 · Q: "allow repeated items like (1,1)" / "repeated events in sequence"
                #   DELETE the next 2 lines to allow repeated-item candidates:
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
                    # HOOK-G6 · Q: "print which sequence matched a candidate" / "debug matching"
                    #   Uncomment next line:
                    # print("  matched", candidate, "in sequence", seq)
            else:
                search(child, i + 1, seq, matched)

    # ONE pass over the dataset for this level.
    for seq in sequences:
        search(root, 0, seq, set())

    return counts


# ----------------------------------------------------------------------
# GSP algorithm
# ----------------------------------------------------------------------
def gsp(sequences, min_sup):  # HOOK-G1 (1/2): add ", max_len=None"
    """Return {frequent_sequence: support_count}."""
    # HOOK-G11 · Q: "validate min_sup" / "reject invalid support value"
    #   Uncomment next 2 lines:
    # if not (0 < min_sup <= 1):
    #     raise ValueError("min_sup must be a fraction in (0, 1]")

    if not sequences:
        return {}

    # HOOK-G11 · Q: "minimum support is given as a COUNT, not a fraction"
    #   REPLACE the next line with the commented line below:
    min_count = math.ceil(min_sup * len(sequences))
    # min_count = int(min_sup) if min_sup > 1 else math.ceil(min_sup * len(sequences))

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
    while current_level:  # HOOK-G1 (2/2): REPLACE this line with the commented line below
    # while current_level and (max_len is None or k <= max_len):
        previous_set = set(current_level)
        candidates = generate_candidates(current_level, previous_set, k)
        # HOOK-G5 · Q: "print candidates before pruning / generated candidates"
        #   Uncomment next line:
        # print(f"k={k} candidates ({len(candidates)}):", sorted(candidates))

        if not candidates:
            break

        counts = count_support_single_scan(sequences, candidates)
        # HOOK-G5b · Q: "print support count of each candidate" / "debug counting"
        #   Uncomment these 2 lines:
        # for cand in sorted(candidates):
        #     print("  candidate", cand, "count", counts[cand])

        next_level = []
        for candidate in candidates:
            if counts[candidate] >= min_count:
                frequent[candidate] = counts[candidate]
                next_level.append(candidate)

        current_level = next_level
        k += 1

    # ==================== OUTPUT HOOKS (flat dict: {sequence: support}) ====================
    # HOOK-G2 · Q: "minimum sequence length L" / "only sequences of length >= L"
    #   Uncomment and set L:
    # frequent = {s: c for s, c in frequent.items() if len(s) >= L}

    # HOOK-G3 · Q: "only sequences containing item X" / "must include item 5"
    #   Uncomment and set x (change to "x not in s" to EXCLUDE item x):
    # frequent = {s: c for s, c in frequent.items() if x in s}

    # HOOK-G4 · Q: "print support as count and percentage" / "show support % per sequence"
    #   Uncomment these 4 lines:
    # n_total = len(sequences)
    # for s, c in sorted(frequent.items()):
    #     print(s, "count:", c, "support: %.2f%%" % (c / n_total * 100))

    # HOOK-G10 · Q: "top N most frequent sequences" / "sort by support descending"
    #   Uncomment these 3 lines and set N:
    # top = sorted(frequent.items(), key=lambda kv: (-kv[1], kv[0]))[:N]
    # for s, c in top:
    #     print(s, c)
    # =======================================================================================

    return frequent


if __name__ == "__main__":
    DATASET = "data.dat"   # <-- EDIT: path to sir's dataset (.dat or .dat.gz)
    MIN_SUP = 0.4          # <-- EDIT: minimum support fraction
    seqs = load_sequences(DATASET)
    print("sequences loaded:", len(seqs))
    res = gsp(seqs, MIN_SUP)
    for seq, support in sorted(res.items(), key=lambda kv: (-kv[1], kv[0])):
        print(seq, support)
