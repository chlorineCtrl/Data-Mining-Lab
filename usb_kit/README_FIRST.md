# READ ME FIRST — Exam USB Kit (CSE 906 Midterm 2)

## Kit contents

```
usb_kit/
├── README_FIRST.md            <- this file
├── CHEATSHEET.md              <- entry points, maps, traps (read in last minutes)
├── LIKELY_MODIFICATION_HOOKS.md <- full hook tables per algorithm
├── SNIPPETS.md                <- reusable edit patterns
├── quickcheck.py              <- stdlib-only sanity checks (run this!)
├── 00_base/                   <- pristine verified base files (DO NOT EDIT)
│   ├── apriori.py  fpgrowth.py  gsp.py  prefixspan.py
├── 01_work/                   <- put working copies here / on lab PC
├── 02_datasets/               <- tiny .dat files + EXPECTED.md
└── 99_backup/                 <- zip backup of the kit
```

All four base files pass their built-in `verify_correctness()` and `quickcheck.py` (12/12).

## Exam morning / lab PC — do this

1. Copy the **4 base `.py` files** from `00_base/` plus `quickcheck.py` to a folder on the lab PC
   (e.g., `Desktop\midterm2\`). Leave `00_base/` untouched on the USB.
2. In PyCharm: File → Open that folder; make sure the interpreter is the lab Python.
3. Run `quickcheck.py` (right-click → Run, or terminal `python quickcheck.py`).
   Expect `12/12 checks passed`. Takes seconds.
4. **Do NOT run `apriori.py` / `fpgrowth.py` / `gsp.py` / `prefixspan.py` directly** —
   their `__main__` calls benchmarks that need large `datasets/` files not on the exam PC.
5. Copy the base file you will modify to a new name for submission only when saving the final answer
   (or keep the name the question asks for).

## During the exam (90 min)

| Time | Action |
|---|---|
| 0–5 min | Copy files, run quickcheck, confirm environment |
| 5–10 min | Read question twice; identify which algorithm(s) and exact requested behaviour |
| 10–15 min | Locate hook in `CHEATSHEET.md` / `LIKELY_MODIFICATION_HOOKS.md`; note output format the question wants |
| 15–65 min | Implement with optional params + defaults; test on inline toy data + dataset given by sir |
| 65–80 min | Re-run quickcheck (expect only intentional differences), verify supports & 1–2 edge cases |
| 80–88 min | Save exact required `.py` filename; keep a copy on USB too |
| 88–90 min | Upload to Google Classroom during the 1-minute internet window. Have credentials ready. |

## Golden rules

- Use optional parameters with defaults (`max_len=None`, `debug=False`) so original calls still work.
- Percentage denominator = **original** `len(transactions)` / `len(sequences)`.
- FP-Growth: edit **both** the single-path branch and the recursive branch.
- GSP/PrefixSpan loader sorts + dedups per line — fix if order/repeats matter.
- Submit the `.py` script only.
