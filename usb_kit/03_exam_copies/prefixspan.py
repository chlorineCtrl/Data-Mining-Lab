"""
CSE 906 Midterm 2 — EXAM COPY of prefixspan.py (stripped, stdlib only).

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
#   HOOK-P1  max pattern length / patterns up to L ...... prefixspan signature + mine() start
#   HOOK-P2  minimum pattern length .................... output hooks before return
#   HOOK-P3  only patterns containing item X ........... output hooks before return
#   HOOK-P4  debug: print current prefix ............... start of mine()
#   HOOK-P5  debug: print projected database ........... Step 3 of mine()
#   HOOK-P6  print support count and percentage ........ output hooks before return
#   HOOK-P7  preserve sequence order / repeated items .. load_sequences line
#   HOOK-P10 top-N / sort by support ................... output hooks before return
#   HOOK-P12 validate min_sup / support given as count . top of prefixspan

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
                # HOOK-P7 · Q: "sequence order matters" / "preserve order" / "repeated items allowed"
                #   The next line SORTS + DEDUPS each line (destroys order/repeats).
                #   If the question needs true sequence order/repeats, REPLACE the next line with:
                # items = tuple(int(x) for x in line.split())
                items = sorted(set(int(x) for x in line.split()))
                if items:
                    sequences.append(tuple(items))

    return sequences


# ----------------------------------------------------------------------
# PrefixSpan algorithm
# ----------------------------------------------------------------------
def prefixspan(sequences, min_sup):  # HOOK-P1 (1/2): add ", max_len=None"
    """
    Return {frequent_sequence: support_count}.

    For every prefix, we build a projected database containing only the
    suffixes that appear after that prefix. We then recurse on it.
    """
    # HOOK-P12 · Q: "validate min_sup" / "reject invalid support value"
    #   Uncomment next 2 lines:
    # if not (0 < min_sup <= 1):
    #     raise ValueError("min_sup must be a fraction in (0, 1]")

    if not sequences:
        return {}

    # HOOK-P12 · Q: "minimum support is given as a COUNT, not a fraction"
    #   REPLACE the next line with the commented line below:
    min_count = math.ceil(min_sup * len(sequences))
    # min_count = int(min_sup) if min_sup > 1 else math.ceil(min_sup * len(sequences))

    result = {}

    def mine(database, prefix):
        # HOOK-P1 (2/2) · Q: "max pattern length L" / "patterns up to length L"
        #   Uncomment next 2 lines (stops extending once the prefix reaches max_len):
        # if max_len is not None and len(prefix) >= max_len:
        #     return
        # HOOK-P4 · Q: "print current prefix at each recursive call" / "trace recursion"
        #   Uncomment next line:
        # print("[prefix]", prefix, "| db size =", len(database))

        # Step 1: count each item once per sequence in this projected DB.
        counts = defaultdict(int)
        for seq in database:
            for item in set(seq):
                counts[item] += 1

        frequent_items = [
            item for item, count in counts.items()
            if count >= min_count
        ]

        if not frequent_items:
            return

        # Step 2: build all child projected databases in one pass.
        projections = {item: [] for item in frequent_items}

        for seq in database:
            used = set()
            for index, item in enumerate(seq):
                if item in projections and item not in used:
                    used.add(item)
                    suffix = seq[index + 1:]
                    if suffix:
                        projections[item].append(suffix)

        # Step 3: record each frequent extension and recurse.
        for item in sorted(frequent_items):
            new_prefix = prefix + (item,)
            result[new_prefix] = counts[item]
            # HOOK-P5 · Q: "print the projected database for each extension" / "show projected DB"
            #   Uncomment next line:
            # print("  extend", new_prefix, "| count", counts[item], "| projected db", projections[item])

            if projections[item]:
                mine(projections[item], new_prefix)

    mine(sequences, ())
    # ==================== OUTPUT HOOKS (flat dict: {pattern: support}) ====================
    # HOOK-P2 · Q: "minimum pattern length L" / "only patterns of length >= L"
    #   Uncomment and set L:
    # result = {p: c for p, c in result.items() if len(p) >= L}

    # HOOK-P3 · Q: "only patterns containing item X" / "must include item 5"
    #   Uncomment and set x (change to "x not in p" to EXCLUDE item x):
    # result = {p: c for p, c in result.items() if x in p}

    # HOOK-P6 · Q: "print support as count and percentage" / "show support % per pattern"
    #   Uncomment these 4 lines (use ORIGINAL len(sequences), not projected db size):
    # n_total = len(sequences)
    # for p, c in sorted(result.items()):
    #     print(p, "count:", c, "support: %.2f%%" % (c / n_total * 100))

    # HOOK-P10 · Q: "top N most frequent patterns" / "sort by support descending"
    #   Uncomment these 3 lines and set N:
    # top = sorted(result.items(), key=lambda kv: (-kv[1], kv[0]))[:N]
    # for p, c in top:
    #     print(p, c)
    # =====================================================================================

    return result


if __name__ == "__main__":
    DATASET = "data.dat"   # <-- EDIT: path to sir's dataset (.dat or .dat.gz)
    MIN_SUP = 0.4          # <-- EDIT: minimum support fraction
    seqs = load_sequences(DATASET)
    print("sequences loaded:", len(seqs))
    res = prefixspan(seqs, MIN_SUP)
    for pattern, support in sorted(res.items(), key=lambda kv: (-kv[1], kv[0])):
        print(pattern, support)
