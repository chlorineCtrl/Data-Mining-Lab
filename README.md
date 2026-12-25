# Data-Mining-Lab

CSE 906 — Data Mining & Warehousing · Midterm 2 practical lab exam preparation.

Exam: Saturday, 26 December 2026, 3:00 PM reporting · Lab Room 709 · 90 minutes · offline Python/PyCharm · submit modified `.py` script.

## Base algorithms (originals, verified)

| File | Entry point | Input | Output |
|---|---|---|---|
| `apriori.py` | `apriori_trie(transactions, min_sup)` | list of sorted unique int tuples | `{"itemsets_by_k": {k: [((items), support), ...]}, "total_frequent", "max_k", "min_sup_count"}` |
| `fpgrowth.py` | `fpgrowth(transactions, min_sup)` | same | `{itemset_tuple: support}` |
| `gsp.py` | `gsp(sequences, min_sup)` | list of int tuples (ordered sequences) | `{sequence_tuple: support}` |
| `prefixspan.py` | `prefixspan(sequences, min_sup)` | same | `{sequence_tuple: support}` |

`min_sup` is a fraction; internal count = `ceil(min_sup * len(data))`. All four built-in `verify_correctness()` pass.

## Study guides

- **`EXAM_INSTRUCTIONS.md`** — exam rules, logistics, submission checklist.
- **`LIKELY_MODIFICATION_HOOKS.md`** — every likely exam modification per algorithm, exact line/function to change, traps, test cases.
- **`CHEATSHEET.md`** (in `usb_kit/`) — one-page quick reference.
- **`SNIPPETS.md`** (in `usb_kit/`) — reusable edit patterns.
- **`PRACTICE_STATUS.md`** — inspection report, risks/limitations, practice order.
- **`progress/`** — `SCOREBOARD.md`, `SESSION_LOG.md`.

## USB kit for exam day (`usb_kit/`)

- `README_FIRST.md` — exam-day checklist with a 90-minute time plan.
- `00_base/` — pristine copies of all 4 base `.py` files.
- `01_work/` — working copies (edit here, never `00_base/`).
- `02_datasets/` — tiny `.dat` fixtures + `EXPECTED.md`.
- `quickcheck.py` — stdlib-only sanity checks (12/12 pass). Run: `python quickcheck.py`.
- `03_exam_copies/` — **the 4 stripped, ready-to-submit exam copies** with commented `# HOOK-` blocks and likely-question keywords inline.
- `99_backup/usb_kit_backup.zip` — zip backup of the kit.

Note: the originals' `__main__` blocks run benchmarks/plots requiring a `datasets/` folder, so **do not run the `00_base` files directly** — use `quickcheck.py` or the `03_exam_copies` versions (which have a simple editable `__main__`).

## Session / chat history (`sessions/`)

- `sessions/transcripts/` — readable Markdown transcripts of the OpenCode sessions, newest last:
  - `03_midterm_2_apriori_prep.md` — the main walkthrough (Apriori, FP-Growth, hooks, USB kit).
  - `02_agent_md_exercise_setup.md`
  - `01_getting_started.md`
- `sessions/raw/` — raw OpenCode session exports (JSON), including tool calls and reasoning. Can be re-imported with `opencode session import <file>`.

## Ignored locally (not in repo)

`.venv/` (machine-specific, stdlib-only code needs no packages), `__pycache__/`, `.idea/`.

## Quick start on another machine

1. Read `PRACTICE_STATUS.md` and `EXAM_INSTRUCTIONS.md`.
2. Open `LIKELY_MODIFICATION_HOOKS.md` and `usb_kit/CHEATSHEET.md`.
3. Copy `usb_kit/03_exam_copies/*.py` + `usb_kit/quickcheck.py` into a folder, run `python quickcheck.py`.
4. Read the chat transcript `sessions/transcripts/03_midterm_2_apriori_prep.md` for the lessons.
