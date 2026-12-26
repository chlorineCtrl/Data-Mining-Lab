# EXAM HALL GUIDE — From USB Copy to Submission (CSE 906 Midterm 2)

Print or read this in the exam hall. It is the step-by-step "what do I do now" guide.
Companion docs: `README_FIRST.md` (kit overview), `CHEATSHEET.md` (algorithm maps),
`LIKELY_MODIFICATION_HOOKS.md` (every hook), `SNIPPETS.md` (edit patterns).

---

## A. First 5 minutes after copying from the USB

On the lab PC, create **one working folder** and put all copied files **flat** in it
(no nested folders on the PC):

```
Desktop\midterm2\
├── apriori.py          ← from USB usb_kit/03_exam_copies/
├── fpgrowth.py         ← from USB usb_kit/03_exam_copies/
├── gsp.py              ← from USB usb_kit/03_exam_copies/
├── prefixspan.py       ← from USB usb_kit/03_exam_copies/
├── quickcheck.py       ← from USB usb_kit/
└── (later) sir's dataset, e.g. data.dat
```

### A1. Open the folder in PyCharm
- **PyCharm → File → Open → select the `midterm2` folder.**
- If PyCharm asks about a venv/interpreter, choose the existing system/lab Python
  interpreter — **do not create a new venv**.

### A2. Run quickcheck first (proves the environment works)
- Open `quickcheck.py`.
- **Right-click inside the editor → Run 'quickcheck'** (or use the green ▶ button).
- Expected output ends with:

  ```
  12/12 checks passed
  ```

- If it fails, see the troubleshooting table below before touching any algorithm.
- This proves Python, the 4 files, and the folder placement are all working. Takes ~1 second.

### A3. Optional 1-minute sanity check on a tiny dataset
- Copy `toy_transactions_5.dat` and `toy_sequences_5.dat` from
  `usb_kit/02_datasets/` into `midterm2\`.
- Open `apriori.py`, change the bottom lines to:

  ```python
  DATASET = "toy_transactions_5.dat"
  MIN_SUP = 0.4
  ```

- Right-click → **Run `apriori.py`**. You should see 6 itemsets:

  ```
  (1,): 3
  (2,): 4
  (3,): 2
  (4,): 2
  (1, 2): 2
  (2, 4): 2
  ```

- Then set `DATASET` back (or wait for sir's file).

> **Important:** running an exam copy before sir gives the dataset, with its default
> `DATASET = "data.dat"`, raises `FileNotFoundError: 'data.dat'`. This is **expected**
> and means nothing is broken — just point `DATASET` at the real file.

---

## B. When the exam starts — your exact process

### Step 1 — Read the whole question once, slowly (2–3 min)
Write on rough paper:
- **Which algorithm(s):** Apriori / FP-Growth / GSP / PrefixSpan.
- **Exact change asked:**
  - max length? minimum length?
  - item filter (only patterns containing item X)?
  - support as count and percentage?
  - debug print? (candidates / conditional pattern base / prefix / projected DB)
  - min support given as a **count** instead of a fraction?
  - preserve sequence order / repeated items?
  - top-N / sort order / validation?
- **Output contract:** what must be **printed** vs **returned**, and exact output format.
- **Dataset filename and `min_sup` value.**
- **Required submission filename.**

### Step 2 — Save a working copy before editing
- **Save As → `apriori_modified.py`** (or the exact filename sir asks for).
- If you break something badly, copy the fresh original from the USB again in 2 seconds.

### Step 3 — Open the matching exam copy and Ctrl+F
Search for a question keyword or `# HOOK-`:

| Question says... | Look for |
|---|---|
| max length / up to length L | `HOOK-xx1` |
| minimum length | `HOOK-xx2` |
| containing item X / include item | `HOOK-xx3` |
| percentage / count: ... support: ... | `HOOK-xx4` or output percentage hook |
| conditional pattern base / conditional tree / single path | FP-Growth debug hooks |
| prefix / projected database / trace recursion | PrefixSpan debug hooks (P4/P5) |
| candidates / matched sequence / support per candidate | GSP debug hooks (G5/G5b/G6) |
| top N / sort by support | `HOOK-xx10` |
| validate min_sup / minimum support is a count | threshold hook (`HOOK-xx11/12`) |
| preserve order / repeated items | loader hooks (`HOOK-G7/G8`, `HOOK-P7`) |

Read the `# Q:` lines under the hook. If the wording matches the question, apply that hook.

### Step 4 — Apply **all numbered parts** of the hook
- Example: FP-Growth max length is `(1/6)` … `(6/6)` — missing even one spot gives wrong output.
- Where a hook says **REPLACE**, delete the original line it replaces.
- For output filters (min length, item filter, percentage), uncomment the block and set the value from the question.

### Step 5 — Point the file at sir's dataset
- Simplest: copy sir's dataset into `midterm2\` and set
  `DATASET = "given_file.dat"`.
- If it lives elsewhere: `DATASET = r"C:\full\path\given_file.dat"`.
- Set `MIN_SUP` to the value from the question.
- If sir gives a **support count** (e.g. "minimum 3 transactions"), use the count-mode hook
  instead of the fraction line.

### Step 6 — Run the file (right-click → Run) and check
- `transactions loaded: N` (or `sequences loaded: N`) matches the number of rows in sir's dataset
  (open the dataset in PyCharm to check N).
- Output obeys the new rule:
  - pattern lengths ≤ max length
  - all patterns contain the required item (if filter)
  - percentages are correct (`count / original total * 100`)
  - debug lines appear / are absent as asked
- Supports look sensible (≥ threshold, count ÷ total = %).

### Step 7 — Edge check and quickcheck
- If time allows, run your modified code on the toy dataset too.
- Rerun `quickcheck.py` to confirm you did not accidentally break something.
  - If the question **intentionally changes base output**, a quickcheck FAIL there is expected —
    read which check failed before worrying.

### Step 8 — If stuck > 8–10 minutes on an error
- Copy the fresh base from USB again.
- Reapply **only the minimal change**.
- Keep it simple; do not redesign the algorithm.

### Step 9 — Last 10 minutes: finalize and submit
- Save the **exact `.py` file** with the required filename.
- Copy it back to the USB as a backup.
- Verify the filename.
- When internet opens, upload to **Google Classroom** as a **`.py` file**
  (not a screenshot, not output, not a zip).
- Confirm the upload succeeded.

---

## C. Troubleshooting table

| Symptom | Fix |
|---|---|
| `FileNotFoundError: 'data.dat'` | Set `DATASET` to the actual path; easiest is putting the dataset in the same folder and using the filename only |
| `NameError: max_len` / `min_sup` | A hook was only partly applied (signature line not changed) |
| `IndentationError` | After uncommenting, spaces must match original block (4 spaces per level) |
| Output unchanged after edit | You applied an output-filter hook with the wrong variable, or edited the wrong copy |
| Every quickcheck fails after uncommenting | The hook changed output shape (expected) **or** you left a stray code line — check the traceback line number |
| `python` not recognized in terminal | Use PyCharm's green **Run** arrows instead of the terminal |

---

## D. Time targets for the 90 minutes

| Time | Target |
|---|---|
| 0–10 min | Copy/verify environment, run quickcheck, read question |
| 10–20 min | Locate hook and decide the exact edit |
| 20–60 min | Edit + run on sir's dataset + verify output |
| 60–80 min | Test edge cases / finalize |
| 80–88 min | Save exact filename, copy to USB |
| 88–90 min | Upload to Google Classroom during the internet window |

---

## E. Golden rules (repeat)

- Optional parameters with defaults (`max_len=None`, `debug=False`) so original calls still work.
- Percentage denominator = **original** `len(transactions)` / `len(sequences)`.
- FP-Growth: edit **both** single-path branch and recursive branch.
- GSP / PrefixSpan loader sorts + dedups per line — replace it if order/repeats matter.
- Submit the `.py` script only.
