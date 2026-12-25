# AGENT.md exercise setup

- Session ID: `ses_d568e6a09ffeeyWp6kgp150PRw`
- Directory: ``
- Created: 2026-12-25 01:05:23
- Last updated: 2026-12-25 01:05:45
- Model: `deepseek/deepseek-flash`
- Total messages: 9

> Visible user/assistant messages exported from OpenCode. Internal reasoning, tool calls, and system notices are omitted. Raw export JSON is in `../raw/`.

---

### User — 2026-12-25 01:05:23

Read AGENT.md completely and follow its instructions.
First inspect my existing algorithm files. Do not modify the originals.
Set up the practice workspace, run safe correctness tests,
and then start Exercise 1. Give me only the task and wait for my attempt.

### Assistant — 2026-12-25 01:05:30

Plan mode is active, so I can’t create or modify files yet. I inspected all four original files and ran their safe `verify_correctness()` checks; all four passed. No originals were modified. Switch to Build/execute mode to let me create `data_mining_practice/`, `PRACTICE_STATUS.md`, and the Exercise 1 starter/test files.

## Exercise 1 — Apriori: maximum itemset length

- **Algorithm:** Trie-based Apriori.
- **File to edit after setup:** `data_mining_practice/exercises/01_apriori_max_length/apriori_max_length.py`
- **Do not edit:** the original `apriori.py`.

Extend the public function to:

```python
apriori_trie(transactions, min_sup, max_length=None)
```

### Required behaviour

- `max_length=None` must preserve the original behaviour exactly.
- A positive integer `max_length=L` must return only frequent itemsets whose lengths are between `1` and `L`.
- Support counts and the existing minimum-support convention must remain unchanged.
- When a limit is active:
  - `itemsets_by_k` must contain no level greater than `L`.
  - `total_frequent` must count only the returned itemsets.
  - `max_k` must be the largest returned itemset length, or `0` if none are returned.
- Do not generate, count, or prune candidate levels beyond `L`.
- `max_length` must be `None` or a positive integer; invalid values must raise `ValueError`, including when the transaction list is empty.
- Preserve the existing Trie structure and algorithm; do not replace it with a brute-force method.

### Edge cases

- `L = 1`
- `L` greater than the longest frequent itemset
- no frequent 1-itemsets
- empty transaction input

### Run

From the exercise directory:

```bash
python3 test_exercise.py
```

Make your changes and tell me when the file is ready. I’ll test it, review it, and give you a score before moving on.
