# READ ME FIRST — Exam USB Kit (CSE 906 Midterm 2)

## Kit contents

```
usb_kit/
├── README_FIRST.md            <- this file
├── EXAM_HALL_GUIDE.md         <- ★ step-by-step: from USB copy to submission ★
├── CHEATSHEET.md              <- entry points, maps, traps (read in last minutes)
├── LIKELY_MODIFICATION_HOOKS.md <- full hook tables per algorithm
├── SNIPPETS.md                <- reusable edit patterns
├── quickcheck.py              <- stdlib-only sanity checks (run this!)
├── 00_base/                   <- pristine original files (reference only, DO NOT EDIT)
│   ├── apriori.py  fpgrowth.py  gsp.py  prefixspan.py
├── 01_work/                   <- put working copies here / on lab PC
├── 02_datasets/               <- tiny .dat files + EXPECTED.md
├── 03_exam_copies/            <- ★ STRIPPED EXAM FILES — COPY THESE TO THE LAB PC ★
│   ├── apriori.py  fpgrowth.py  gsp.py  prefixspan.py
└── 99_backup/                 <- zip backup of the kit
```

- `03_exam_copies/` = stripped, stdlib-only, ready to run and submit. Same base behavior
  as `00_base/` (quickcheck 12/12 passes), but **with commented exam hooks in place**.
- All original base files pass their built-in `verify_correctness()` and `quickcheck.py` (12/12).

## How the exam copies work

Every exam copy has:
1. **SEARCH INDEX** at the top: `# HOOK-A1`, `HOOK-A2`, ... with the question keywords and location.
2. **Inline `# HOOK-...` blocks** directly beside the code they modify, each with
   `# Q: "likely question wording"` lines and commented replacement code.
3. `DATASET` and `MIN_SUP` to edit at the bottom (inside `if __name__ == "__main__":`).

In the exam hall:
1. Open the relevant exam copy and Ctrl+F for a keyword from the question (e.g. `max length`,
   `percentage`, `containing item`, `repeated`, `conditional pattern base`, `prefix`,
   `projected database`, `candidates`, `count`) or for `# HOOK-`.
2. If a `# Q:` line matches the question: uncomment its code, and where marked **REPLACE**,
   delete the original line it replaces.
3. Hooks numbered `(1/6)`, `(2/6)`... must **all** be applied (FP-Growth max length has 6 spots).
4. Set `DATASET` (sir's given path) and `MIN_SUP`, then run the file in PyCharm.
5. Run `quickcheck.py` to check base behavior wasn't broken by your edit.

## Exam morning / lab PC — do this

> Full step-by-step exam-hall walkthrough (startup, process, troubleshooting, time targets):
> **`EXAM_HALL_GUIDE.md`**. Short version below.

1. Copy the **4 `.py` files from `03_exam_copies/`** plus `quickcheck.py` to a folder on the
   lab PC (e.g., `Desktop\midterm2\`). Leave the USB untouched.
2. In PyCharm: File → Open that folder; make sure the interpreter is the lab Python.
3. Run `quickcheck.py` (right-click → Run, or terminal `python quickcheck.py`).
   Expect `12/12 checks passed`. Takes seconds.
4. Running an exam-copy file directly is fine (its `__main__` loads `DATASET`), but
   **do NOT run files from `00_base/` directly** — their `__main__` calls benchmarks that
   need large `datasets/` files not on the exam PC.
5. Save the final modified script with the exact filename the question asks for.

## During the exam (90 min)

| Time | Action |
|---|---|
| 0–5 min | Copy exam copies + quickcheck, run quickcheck, confirm environment |
| 5–10 min | Read question twice; identify which algorithm(s) and exact requested behaviour |
| 10–15 min | Ctrl+F the exam copy for question keywords / `# HOOK-`; match a `# Q:` line |
| 15–65 min | Apply hook(s), set DATASET/MIN_SUP, run on sir's dataset, check output |
| 65–80 min | Re-run quickcheck (expect only intentional differences), verify supports & 1–2 edge cases |
| 80–88 min | Save exact required `.py` filename; keep a copy on USB too |
| 88–90 min | Upload to Google Classroom during the 1-minute internet window. Have credentials ready. |

## Golden rules

- Use optional parameters with defaults (`max_len=None`, `debug=False`) so original calls still work.
- Percentage denominator = **original** `len(transactions)` / `len(sequences)`.
- FP-Growth: edit **both** the single-path branch and the recursive branch.
- GSP/PrefixSpan loader sorts + dedups per line — fix if order/repeats matter.
- Submit the `.py` script only.
