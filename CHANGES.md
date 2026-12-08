# Changes

## v1.2 (2026-12-07)
- `figures/` added: seven closer views on single questions (places, overlapping tests, platforms, Georgia and Ukraine in order, USAID's
  own image, the amounts the documents print), each with a table of every element and claim on it; `figures/README.md` says which frozen
  version each is drawn on and how it was checked. Five are drawn on version 2026-12-07a, two on 2026-12-07c.
- The README now shows the plain-fit figure first, then the figure of all activities.
- `versions/2026-12-07a/ERRATA.md` and `versions/2026-12-07a/programs_and_parts.tsv` added: the figure of that version counts programs
  described as a whole and also each of their named parts, and its footer does not say so (from version 2026-12-07c on the figures do).
  No file of that version is changed.
- `DATA_PIN.txt` now names data release v1.1 (the documents, text and rows of v1.0 unchanged, with the files for querying added).
- No count of activities, rows or tests changes; no table of version 2026-12-07c changes.

## v1.1 (2026-12-07)
- `cuts/amounts.v2.tsv` and `cuts/ERRATA.md` added (also under `versions/2026-12-07c/cuts/`). The `scope` column of `cuts/amounts.tsv`
  was judged against single passages, not against the catalogue activity a line is listed under; where the catalogue activity is a whole
  program, the program's own budget could carry "larger program or award". `amounts.v2.tsv` adds `scope_for_the_catalogue_activity`,
  judged again for all 110 lines by two independent readers (their tables and the supervisor's five decisions are in `method/checks/`),
  and `page_of_the_for_words`. `amounts.tsv` is left as built. No count of activities, rows or tests changes.
- Known and not yet changed in the catalogue: activities `c1_05-a009` and `c1_06-a003` quote the same $450,000 request line from copies
  of one funding request and are listed as two activities with no pair recorded between them.

## v1.0 (2026-12-07)
- First release: frozen versions 2026-12-07a and 2026-12-07c.
