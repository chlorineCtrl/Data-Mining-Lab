# CSE 906: Data Mining & Warehousing — Midterm 2 Exam Instructions

## Exam logistics

| Item | Detail |
|---|---|
| Date | Saturday, 26 December 2026 |
| Reporting time | Before 3:00 PM (arrive early — lost time is not compensated) |
| Duration | 1.5 hours (90 minutes) |
| Venue | Lab Room 709 (Lab PCs) |
| Format | One single problem for everyone (no options) |
| Environment | Offline Python on PyCharm on lab PCs |
| Internet | Off during the exam; enabled only for the last 1 minute for upload |

## What to bring (mandatory)

A USB pendrive containing **4 working base algorithm codes in Python**:

- [ ] Apriori
- [ ] FP-Growth
- [ ] GSP
- [ ] PrefixSpan

- All 4 must be in running condition before exam day. No complaints about non-working base code will be entertained.
- Optional: 1–2 small datasets on the USB for a 1-minute sanity check at the start.

## Rules

- No personal laptops.
- Everyone must take the exam on the lab PCs.
- Strictly offline.
- If a lab PC fails to detect the USB, sir will switch the PC or arrange brief access to copy files.
- If assigned code was written on another platform/IDE/language, port and test it in PyCharm before exam day.

## Exam flow

1. Copy the 4 base codes onto the lab PC at the start (from USB).
2. Sir provides the dataset(s) with the question paper.
3. The question asks you to modify specific parts of 1 or 2 of the four algorithms.
4. Understand your own code structure — where the tree/structure is built, where mining/pattern generation happens — so you can locate and implement changes quickly.
5. Submit the **modified Python script (`.py` file)** — not the output — to the Google Classroom Mid 2 Exam link.

## Personal reminders (derived)

- Base code entry points to know by heart:
  - Apriori: `apriori.apriori_trie(transactions, min_sup)`
  - FP-Growth: `fpgrowth.fpgrowth(transactions, min_sup)`
  - GSP: `gsp.gsp(sequences, min_sup)`
  - PrefixSpan: `prefixspan.prefixspan(sequences, min_sup)`
- `min_sup` in all 4 is a **fraction**, converted via `math.ceil(min_sup * len(data))`.
- Do NOT run the `.py` files directly on exam day — their `__main__` blocks run benchmarks that expect a `datasets/` folder. Test by importing the entry point or calling `verify_correctness()`.
- Common modification patterns: max pattern/sequence length, filter by required item, return/print support count + percentage, print intermediate structures (conditional pattern bases / projected DB / candidates), validate `min_sup`.
- Datasets: Apriori/FP-Growth = transactions (itemsets, order irrelevant, sorted+deduped by loader). GSP/PrefixSpan = sequences (order matters, loader sorts+dedups per line — confirm against dataset spec).
- Keep changes minimal and preserve original algorithm logic; exam is time-boxed at 90 minutes.
- UTF-8 safe, stdlib only. No third-party installs on lab PCs.
