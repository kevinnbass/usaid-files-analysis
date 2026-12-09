# Known errors of version 2026-12-07c

Version 2026-12-07c of the catalogue was published on 2026-12-07. The errors below were found after that: by a second pass over the
catalogue for its next version, and by an audit of the catalogue's checks (its report is not in the repositories;
`method/checks/known_errors/known_errors.tsv` names the source of each line). The frozen version's files stay byte for byte
(`versions/2026-12-07c/`, `activities/`, `figure/`, and every pack's pictures and tables); the joins and corrections enter the next
version of the catalogue. Every figure on this page is counted from the tables of `method/checks/known_errors/` by
`method/scripts/check_changes_entry.py` (`method/checks/changes_entry_fields.tsv` gives each figure with its table and rule). Numbers
"as they would be" are a script's count over the pair tables, not a new count of the catalogue. Nothing here is a share of USAID's work
or budget.

`known_errors.tsv` lists 316 known errors, by kind: `joined_quotation` 207, `entry_part_of_rows` 56, `double_count` 18, `dropped_letters` 16, `label_on_8` 10, `draft_without_word` 4, `readme_statement` 4, `cut_quotation` 1. `SOURCES.tsv` names the table each file of the folder
is made from.

## Quotations that run two table cells or columns together (`joined_quotation`)
207 quotation fields (181 `quote`, 26 `quote2`; 57 of them on rows with a test, in 43
documents) run words of two cells or columns of a table or slide together, as the page's text layer or OCR reads them. Each stands in
`joined_quotations.tsv` with its corrected words; all 207 corrected words were read exact on the page image. The words are
those of the page; what is wrong is the order and the run of two cells as one sentence. In 43 of them the corrected quotation
also holds words that the published quotation did not. `table_row_quotes.tsv` (81 lines) lists the quotations of rows taken
from table rows, as published and as a table row.

## A quotation cut where a label of the table stands on its lines (`cut_quotation`)
1 quotation field (`x1_33-037` quote (publication-022 p. 54)) began with the last word of the sentence before it and stopped where the text layer sets a
label of the table's other column on the sentence's lines; the rest of the sentence stood in its `quote2`, which stopped short of the
sentence's end. No word of another cell stood in it, so it is not among the joined quotations. Its corrected words, the whole sentence,
were read exact on the page image (1 of 1; `known_errors.tsv`, its `detail`).

## Letters dropped by a text layer (`dropped_letters`)
The text layer of publication-004 drops letters (`text_layer_pages.tsv`, `text_layer_quotes.tsv`). 16 quotation fields of
15 rows (2 with a test), on pp. 2, 3, 4 and 5, stand in version 2026-12-07c with letters missing. The same memo
stands whole in publication-010 (`twin_rows.tsv`, 18 lines). For the next version, 14 are corrected from the
OCR of the page and 2 are open: not found in the OCR of their page (`layer_corrections.tsv`).

## Activities counted twice (`double_count`)
Two pair readers each judged 11 pairs (`pairs_n1.tsv`) and 10 more (`pairs_r6.tsv`) to be one activity; none was
joined, and none is among the pairs `activities/pairs_kept_apart_or_merged.tsv` lists. With the supervisor's joins of the same memo
standing in two files (`twin_rows.tsv`), the merge audit was given 23 joins and upheld 23 (`merge_audit_c7.tsv`). In
version 2026-12-07c they form 18 groups (2 of them join three activities): its 610 activities would be
590; version 2026-12-07a's 410 would be 409 (`joins_effect_on_c.tsv`, every count of each version
that a join changes; `joins_effect_on_posted.tsv`, every claim line of a published pack whose number changes).

## Entries the final check judged on part of their rows (`entry_part_of_rows`)
The maker of the final check (`method/scripts/make_actcheck_lanes.py`) gave a final reader at most the first 6 rows of an
activity-and-test entry. 56 entries held 220 rows carrying the test that no final reader was given (by reason:
row moved in by a merge 158, test added later 47, new row 15). For the next version, wave fw2e read every such entry with all its rows: 130 items on
65 entries, verdicts stands 121, grade_too_high 7, grade_too_low 2 (`final_check_fw2e.tsv`).

## Labels judged on the first members (`label_on_8`)
The maker of the label check (`method/scripts/make_labelcheck_lanes.py`) gave a reader at most the first 8 rows of
an activity: the labels of 10 activities with more rows were judged on part of them.

## Parts marked draft whose page does not say draft (`draft_without_word`)
4 parts of documents were marked `draft` in version 2026-12-07c (62 rows, 30 with a test) on
words that say "DISCUSSION PAPER" or "For Discussion Purposes", not draft (`status_rulings.tsv`). `status_draft_drawn.tsv` lists the
1054 places, in 25 files of the two repositories and the project, that call a row of theirs a draft.

## Statements of the READMEs that did not hold (`readme_statement`)
4 lines. This release corrects the statements of its own texts: `text_corrections.tsv` gives each of the 10
before and after, with its reason. The lines on the figure check's objections are keyed now (`figcheck_dispositions_keyed.tsv`,
16 lines). The data repository is not rebuilt in this release: its statements stand as published.

## Posted pictures
A picture stays as it was posted. `posted_figures.tsv` lists 72 elements of 16 pictures (12 of them
posted, the others pictures of the same packs) that do not hold, each with the rule that found it (count 33, joins 18, plain 7, final 6, draft 5, amounts 2, test_off 1), the number as
printed and as it would be.

## Quotations that stand only in the OCR of a scanned page
For version 2026-12-07c, a quotation that stands only in the OCR of a scanned page was read on the page image when its row carried a
test; the quotations of the other rows were not. For the next version, wave v4p read such quotations on the page images: 551
quotation fields (`ocr_reading_v4p.tsv`), 547 read exact and 4 that differ from the page. Its readers were
also given 72 items altered on purpose and caught 72 (`ocr_reading_v4p_key_score.tsv`). The supervisor
wrote 9 dispositions of the fields that differ or that two readings judged differently
(`ocr_reading_v4p_dispositions.tsv`): 1 stands as it is; 8 change the next version's quotation
(corrected, re-cut by the page's cells or narrowed; no word added) only once a further wave, v4q, reads the corrected words exact.
5 quotation fields of the next version have no exact reading on a page image yet (`ocr_still_unread.tsv`). These are
findings about the next version's rows: the quotations of version 2026-12-07c stand as published.
