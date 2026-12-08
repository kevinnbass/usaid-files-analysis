# Topic figures

7 figures on single questions, each drawn from tables of this repository: frozen outputs, extracts of them in `figures/sources/`, or a corrected table added beside a frozen version (each figure below names its table). The two main figures are in `figure/`: one shows every activity under the six tests (610), the other the 363 that are a plain fit under at least one; these are closer views.

Beside each picture: `elements.tsv`, every element drawn on it with its text; 1330 of the 1370 elements say where their text or number comes from (`source`, or `record_id`: the line of `claims.tsv` behind it), and the other 40 (labels, legends, titles and 1 note on the map, overlaps and platforms figures) do not. Where a figure has one (5 of the 7), `claims.tsv` gives one line per claim: for the amounts, own-image, Georgia and Ukraine figures with the activity, row, document and page behind it; for the platforms figure with the table cell it comes from. Paths that begin `versions/`, `cuts/` or `figures/` are in this repository; paths that begin `text/` are in the data repository (https://github.com/kevinnbass/usaid-files-data). `figures/sources/` holds the extracts the figures were drawn from.

Read each figure with the version it names. 5 are drawn on version 2026-12-07a (410 activities), 2 on version 2026-12-07c (610 activities); a count on a figure of the earlier version is not the count of the later one. The limits in the main `README.md` apply to every figure: the administration chose which files to post, so nothing here is a share of USAID's work or budget; a proposal is not something that happened; a program and its named parts are both counted.

**How they were made and checked.** The pictures were drawn outside this repository's scripts, from the tables named below, and each was checked before it was shown to anyone: its numbers against the tables (by script for the map, overlaps, platforms and amounts figures; by the independent reader for the other three), its quotations against the pages, and (for the four figures with quotations) by an independent reader given a copy of the claim table with false lines planted in it, to measure what the reader misses. The checkers were language models (`method/models.tsv`, "independent reader of a topic figure's claim table"). The keys of the false lines planted in the copies the independent readers checked are in `method/keys/` (`storycheck_*.tsv`, see `method/keys/README.md`), so how many were planted can be recounted from this repository. The other records of these checks (the readers' reports, the script comparisons, the lists of changes required before a figure passed, the sha256 of each final build, and the claim tables with their lines on caption notes) are kept by the author outside this repository, so the rest of what the "Check" lines below report cannot be recounted from it. The pictures here are byte for byte the final builds, in which every required change was confirmed. In the tables, "the owner" and "the supervisor" mean the compiler of the catalogue, who made these checks, and "my", "this lane" or "the build" the drawing of the figure; files they cite such as `wording.tsv`, `BRIEF.md` or `OWNER_CHECK_*.txt` are working files of the drawing and are not in this repository. Lines of the claim tables about caption notes that are not on a picture were left out.

## The USAID Files' activities name 58 countries and territories; Georgia and Ukraine lead, with 28 each

![The USAID Files' activities name 58 countries and territories; Georgia and Ukraine lead, with 28 each](map/map.png)

- Version: 2026-12-07a. Drawn from `versions/2026-12-07a/cuts/places.tsv`.
- Tables: `map/elements.tsv` (135 elements).
- Check: Every number and label was compared by script with `versions/2026-12-07a/cuts/places.tsv` (135 elements, 115 table cells, no mismatch) and the picture was looked at; four wordings were changed before it passed.

## 86 of the 410 activities meet two or more tests, most often messaging and USAID's own image (53)

![86 of the 410 activities meet two or more tests, most often messaging and USAID's own image (53)](overlaps/overlaps.png)

- Version: 2026-12-07a. Drawn from `versions/2026-12-07a/cuts/overlaps.tsv`.
- Tables: `overlaps/elements.tsv` (43 elements).
- Check: Compared by script with `versions/2026-12-07a/cuts/overlaps.tsv` (43 elements, 36 table cells, no mismatch) and looked at; two changes were required first, one of them the sentence saying that the largest pair is partly so by definition.

## Of the 51 activities under the platforms test, 24 name Meta or its products (Facebook, Instagram, WhatsApp), 8 Google or YouTube, 4 Twitter

![Of the 51 activities under the platforms test, 24 name Meta or its products (Facebook, Instagram, WhatsApp), 8 Google or YouTube, 4 Twitter](platforms/platforms.png)

- Version: 2026-12-07a. Drawn from `versions/2026-12-07a/cuts/platforms.v2.tsv`.
- Tables: `platforms/elements.tsv` (47 elements), `platforms/claims.tsv` (53 lines).
- Check: Drawn from the corrected table `versions/2026-12-07a/cuts/platforms.v2.tsv` (see the `ERRATA.md` beside it); compared by script (47 elements, 36 table cells, no mismatch) and looked at; one foot sentence was replaced.

## Georgia, move by move: what the USAID Files show USAID and the work it supported doing there

![Georgia, move by move: what the USAID Files show USAID and the work it supported doing there](georgia_timeline/georgia_timeline.png)

- Version: 2026-12-07a. Drawn from `figures/sources/georgia_2026-12-07a.tsv`.
- Tables: `georgia_timeline/elements.tsv` (150 elements), `georgia_timeline/claims.tsv` (121 lines).
- Check: An independent reader checked the lines of the claim table against the pages on a copy with 6 false lines planted in it and reported all 6; it also found one real fault in the table, which was corrected. Six changes were required before the figure passed.

## The USAID Files: 109 activities under the test "promoting USAID's own image"; 85 are a plain fit

![The USAID Files: 109 activities under the test "promoting USAID's own image"; 85 are a plain fit](own_image/own_image.png)

- Version: 2026-12-07a. Drawn from `figures/sources/T5_2026-12-07a.tsv`.
- Tables: `own_image/elements.tsv` (294 elements), `own_image/claims.tsv` (138 lines).
- Check: An independent reader checked the claim table on a copy with 7 planted false lines and reported all 7; no number was wrong. Six changes were required before the figure passed.

## Ukraine, move by move: what the USAID Files show USAID and the work it supported doing there

![Ukraine, move by move: what the USAID Files show USAID and the work it supported doing there](ukraine_timeline/ukraine_timeline.png)

- Version: 2026-12-07c. Drawn from `figures/sources/ukraine_2026-12-07c.tsv`.
- Tables: `ukraine_timeline/elements.tsv` (153 elements), `ukraine_timeline/claims.tsv` (309 lines).
- Check: An independent reader checked the claim table on a copy with 9 planted false lines, reported all 9 and found three real faults. Words that exist only as OCR text were compared with the page images of five pages. Eight changes were required before the figure passed.

## The dollar amounts the USAID Files print, in the documents' own words (1 of 2): what the documents show paid for / The dollar amounts the USAID Files print, in the documents' own words (2 of 2): amounts printed in plans, drafts and requests

![The dollar amounts the USAID Files print, in the documents' own words (1 of 2): what the documents show paid for](amounts/amounts_1_paid_for.png)

![The dollar amounts the USAID Files print, in the documents' own words (2 of 2): amounts printed in plans, drafts and requests](amounts/amounts_2_proposed.png)

- Version: 2026-12-07c. Drawn from `versions/2026-12-07c/cuts/amounts.v2.tsv`.
- Tables: `amounts/elements.tsv` (548 elements), `amounts/claims.tsv` (102 lines).
- Check: An independent reader checked a first build on a copy with 8 planted false cells, reported all 8 and found two faults of order and nine of text. The figure was then rebuilt from the corrected table `cuts/amounts.v2.tsv` and checked again by script (59 lines against that table: scope, grade badge, order, pages, coverage; nothing wrong) and by eye; one sentence was changed.
