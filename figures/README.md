# Topic figures

7 figures on single questions, each drawn from tables of this repository: frozen outputs, extracts of them in `figures/sources/`, or a corrected table added beside a frozen version (each figure below names its table). The two main figures are in `figure/`: one shows every activity under the six tests (610), the other the 363 that are a plain fit under at least one; these are closer views.

Beside each picture: `elements.tsv`, every element drawn on it with its text; 1330 of the 1370 elements say where their text or number comes from (`source`, or `record_id`: the line of `claims.tsv` behind it), and the other 40 (labels, legends, titles and 1 note on the map, overlaps and platforms figures) do not. Where a figure has one (5 of the 7), `claims.tsv` gives one line per claim: for the amounts, own-image, Georgia and Ukraine figures with the activity, row, document and page behind it; for the platforms figure with the table cell it comes from. Paths that begin `versions/`, `cuts/` or `figures/` are in this repository; paths that begin `text/` are in the data repository (https://github.com/kevinnbass/usaid-files-data). `figures/sources/` holds the extracts the figures were drawn from.

Read each figure with the version it names. 5 are drawn on version 2026-12-07a (410 activities), 2 on version 2026-12-07c (610 activities); a count on a figure of the earlier version is not the count of the later one. The limits in the main `README.md` apply to every figure: the administration chose which files to post, so nothing here is a share of USAID's work or budget; a proposal is not something that happened; a program and its named parts are both counted.

**How they were made and checked.** Each folder now holds a pack that rebuilds its picture from the tables named below (`build/`: the scripts and their inputs; `REPRODUCE.md`: the command, the software and what the last rebuild gave, summed up in the line "Rebuilt" under each figure; `check_figure.py`: the check of every element), and each picture was checked before it was shown to anyone: its numbers against the tables (by script for the map, overlaps, platforms and amounts figures; by the independent reader for the other three), its quotations against the pages, and (for the four figures with quotations) by an independent reader given a copy of the claim table with false lines planted in it, to measure what the reader misses. The checkers were language models (`method/models.tsv`, "independent reader of a topic figure's claim table"). The keys of the false lines planted in the copies the independent readers checked are in `method/keys/` (`storycheck_*.tsv`, see `method/keys/README.md`), so how many were planted can be recounted from this repository. The other records of these checks (the readers' reports, the script comparisons, the lists of changes required before a figure passed, the sha256 of each final build, and the claim tables with their lines on caption notes) are not in this repository (the author keeps them), so the rest of what the "Check" lines below report cannot be recounted from it. The pictures here are byte for byte the final builds, in which every required change was confirmed. In the tables, "the owner" and "the supervisor" mean the compiler of the catalogue, who made these checks, and "my", "this lane" or "the build" the drawing of the figure; files they cite such as `wording.tsv`, `BRIEF.md` or `OWNER_CHECK_*.txt` are working files of the drawing and are not in this repository. Lines of the claim tables about caption notes that are not on a picture were left out.

## The USAID Files' activities name 58 countries and territories; Georgia and Ukraine lead, with 28 each

![The USAID Files' activities name 58 countries and territories; Georgia and Ukraine lead, with 28 each](map/map.png)

- Version: 2026-12-07a. Drawn from `versions/2026-12-07a/cuts/places.tsv`.
- Tables: `map/elements.tsv` (135 elements).
- Check: Every number and label was compared by script with `versions/2026-12-07a/cuts/places.tsv` (135 elements, 115 table cells, no mismatch) and the picture was looked at; four wordings were changed before it passed.
- Posted: not this picture. Its later version was posted: `posted/places_68/` (Dec 7, 10:03 PM, US Central time), every country and territory the 610 activities of version 2026-12-07c name (68), ranked, with a quoted line for each of the most named; this map shows the 58 named by the 410 activities of version 2026-12-07a.
- Rebuilt (`map/REPRODUCE.md`; `map/RUN.txt`, the pack's trial on copies of the two repositories): the picture (3000 x 3124) and elements.tsv have the published bytes. check_figure.py: CHECK PASS 135 elements; --control: CONTROL PASS 2 of 2 changes reported. The same commands, run the same way on copies of analysis-v1.3 and data-v1.2 (released while this pack was built) at 2026-12-08T06:26:29Z: every comparison, check and control printed the same result.

## 86 of the 410 activities meet two or more tests, most often messaging and USAID's own image (53)

![86 of the 410 activities meet two or more tests, most often messaging and USAID's own image (53)](overlaps/overlaps.png)

- Version: 2026-12-07a. Drawn from `versions/2026-12-07a/cuts/overlaps.tsv`.
- Tables: `overlaps/elements.tsv` (43 elements).
- Check: Compared by script with `versions/2026-12-07a/cuts/overlaps.tsv` (43 elements, 36 table cells, no mismatch) and looked at; two changes were required first, one of them the sentence saying that the largest pair is partly so by definition.
- Posted: no post that `POSTED.md` lists (the author's posts of 2026-12-07 and 2026-12-08, US Central time, that show a file of this repository) shows this picture.
- Rebuilt (`overlaps/REPRODUCE.md`; `overlaps/RUN.txt`, the pack's trial on copies of the two repositories): the picture (3000 x 3076) and elements.tsv have the published bytes. check_figure.py: CHECK PASS 43 elements; --control: CONTROL PASS 2 of 2 changes reported. The same commands, run the same way on copies of analysis-v1.3 and data-v1.2 (released while this pack was built) at 2026-12-08T06:26:32Z: every comparison, check and control printed the same result.

## Of the 51 activities under the platforms test, 24 name Meta or its products (Facebook, Instagram, WhatsApp), 8 Google or YouTube, 4 Twitter

![Of the 51 activities under the platforms test, 24 name Meta or its products (Facebook, Instagram, WhatsApp), 8 Google or YouTube, 4 Twitter](platforms/platforms.png)

- Version: 2026-12-07a. Drawn from `versions/2026-12-07a/cuts/platforms.v2.tsv`.
- Tables: `platforms/elements.tsv` (47 elements), `platforms/claims.tsv` (53 lines).
- Check: Drawn from the corrected table `versions/2026-12-07a/cuts/platforms.v2.tsv` (see the `ERRATA.md` beside it); compared by script (47 elements, 36 table cells, no mismatch) and looked at; one foot sentence was replaced.
- Posted: not this picture. Its later version was posted: `posted/platforms_90/` (Dec 7, 9:18 PM, US Central time; by the author's record, the post attached the first of its two images), the 90 activities of version 2026-12-07c under the platforms test, with cards of quoted passages; this figure shows the 51 of version 2026-12-07a.
- Rebuilt (`platforms/REPRODUCE.md`; `platforms/RUN.txt`, the pack's trial on copies of the two repositories): the picture (3000 x 3040) and elements.tsv have the published bytes. check_figure.py: CHECK PASS 47 elements (claims.tsv: 53 lines, 43 numbers checked); --control: CONTROL PASS 2 of 2 changes reported. The same commands, run the same way on copies of analysis-v1.3 and data-v1.2 (released while this pack was built) at 2026-12-08T06:26:35Z: every comparison, check and control printed the same result.

## Georgia, move by move: what the USAID Files show USAID and the work it supported doing there

![Georgia, move by move: what the USAID Files show USAID and the work it supported doing there](georgia_timeline/georgia_timeline.png)

- Version: 2026-12-07a. Drawn from `figures/sources/georgia_2026-12-07a.tsv`.
- Tables: `georgia_timeline/elements.tsv` (150 elements), `georgia_timeline/claims.tsv` (121 lines).
- Check: An independent reader checked the lines of the claim table against the pages on a copy with 6 false lines planted in it and reported all 6; it also found one real fault in the table, which was corrected. Six changes were required before the figure passed.
- Posted: Dec 7, 4:43 PM; Dec 7, 5:57 PM (US Central time; `POSTED.md` gives each post, the picture as X served it and the match).
- Rebuilt (`georgia_timeline/REPRODUCE.md`; `georgia_timeline/RUN.txt`, the pack's trial on copies of the two repositories): every picture and elements.tsv rebuilt EQUAL byte for byte to the published files; check: CHECK PASS 150 elements; control: CONTROL PASS 2 of 2 planted changes reported.

## The USAID Files: 109 activities under the test "promoting USAID's own image"; 85 are a plain fit

![The USAID Files: 109 activities under the test "promoting USAID's own image"; 85 are a plain fit](own_image/own_image.png)

- Version: 2026-12-07a. Drawn from `figures/sources/T5_2026-12-07a.tsv`.
- Tables: `own_image/elements.tsv` (294 elements), `own_image/claims.tsv` (138 lines).
- Check: An independent reader checked the claim table on a copy with 7 planted false lines and reported all 7; no number was wrong. Six changes were required before the figure passed.
- Posted: Dec 7, 4:55 PM (US Central time; `POSTED.md` gives each post, the picture as X served it and the match).
- Rebuilt (`own_image/REPRODUCE.md`; `own_image/RUN.txt`, the pack's trial on copies of the two repositories): every picture and elements.tsv rebuilt EQUAL byte for byte to the published files; check: CHECK PASS 294 elements; control: CONTROL PASS 2 of 2 planted changes reported.

## Ukraine, move by move: what the USAID Files show USAID and the work it supported doing there

![Ukraine, move by move: what the USAID Files show USAID and the work it supported doing there](ukraine_timeline/ukraine_timeline.png)

- Version: 2026-12-07c. Drawn from `figures/sources/ukraine_2026-12-07c.tsv`.
- Tables: `ukraine_timeline/elements.tsv` (153 elements), `ukraine_timeline/claims.tsv` (309 lines).
- Check: An independent reader checked the claim table on a copy with 9 planted false lines, reported all 9 and found three real faults. Words that exist only as OCR text were compared with the page images of five pages. Eight changes were required before the figure passed.
- Posted: Dec 7, 5:08 PM; Dec 7, 7:08 PM (US Central time; `POSTED.md` gives each post, the picture as X served it and the match).
- Rebuilt (`ukraine_timeline/REPRODUCE.md`; `ukraine_timeline/RUN.txt`, the pack's trial on copies of the two repositories): every picture and elements.tsv rebuilt EQUAL byte for byte to the published files; check: CHECK PASS 153 elements; control: CONTROL PASS 2 of 2 planted changes reported.

## The dollar amounts the USAID Files print, in the documents' own words (1 of 2): what the documents show paid for / The dollar amounts the USAID Files print, in the documents' own words (2 of 2): amounts printed in plans, drafts and requests

![The dollar amounts the USAID Files print, in the documents' own words (1 of 2): what the documents show paid for](amounts/amounts_1_paid_for.png)

![The dollar amounts the USAID Files print, in the documents' own words (2 of 2): amounts printed in plans, drafts and requests](amounts/amounts_2_proposed.png)

- Version: 2026-12-07c. Drawn from `versions/2026-12-07c/cuts/amounts.v2.tsv`.
- Tables: `amounts/elements.tsv` (548 elements), `amounts/claims.tsv` (102 lines).
- Check: An independent reader checked a first build on a copy with 8 planted false cells, reported all 8 and found two faults of order and nine of text. The figure was then rebuilt from the corrected table `cuts/amounts.v2.tsv` and checked again by script (59 lines against that table: scope, grade badge, order, pages, coverage; nothing wrong) and by eye; one sentence was changed.
- Posted: Dec 7, 5:30 PM (US Central time; `POSTED.md` gives each post, the picture as X served it and the match).
- Rebuilt (`amounts/REPRODUCE.md`; `amounts/RUN.txt`, the pack's trial on copies of the two repositories): every picture and elements.tsv rebuilt EQUAL byte for byte to the published files; check: CHECK PASS 548 elements; control: CONTROL PASS 2 of 2 planted changes reported.

## The other packs

The two main figures, the count tables and the pictures in `posted/` (`POSTED.md`) have packs of the same kind; `AGENTS.md` gives every command and the line it ends with.

- the two main figures, `figure/` (and version 2026-12-07a's in `versions/2026-12-07a/`): the four PNG pictures and all twelve tables (figure_table, figure_rows, figure_elements, each with _plain_fit, of both versions) have the published bytes. The four SVGs differ from the published ones, and only in the build time written into <dc:date> and in the random suffixes of two clip-path names; with those set aside (build/compare_svg.py) each equals the published SVG. Not a pixel comparison: the SVGs are text; the element texts are identical (figure_elements*.tsv: same bytes). check_figure.py: CHECK PASS 328 elements; --control: CONTROL PASS 2 of 2 changes reported. The same commands, run the same way on copies of analysis-v1.3 and data-v1.2 (released while this pack was built) at 2026-12-08T06:26:24Z: every comparison, check and control printed the same result. (`figure/REPRODUCE.md`, `figure/RUN.txt`).
- the count tables, `cuts/`: every table of both versions has the published bytes (version 2026-12-07c: all nine files, the same bytes as both cuts/ and versions/2026-12-07c/cuts/; version 2026-12-07a: kinds, overlaps, places, platforms, platforms.v2). Version a's CUTS.md differs only by its last section, "## Check of these tables" (6 lines: a blank line, the heading and 4 lines of text), which the compiler wrote by hand after an independent recount; the diff's exit status 1 is that difference. No picture, so no pixel comparison and no check_figure.py: the byte comparison is the check. The same commands, run the same way on copies of analysis-v1.3 and data-v1.2 (released while this pack was built) at 2026-12-08T06:26:29Z: every comparison, check and control printed the same result. (`cuts/REPRODUCE.md`, `cuts/RUN.txt`).
- `posted/platforms_90/`: the trial at this place (copies of the draft of release analysis-v1.4 and of release data-v1.2): the command exited 0; figure/platforms_90_1.png byte for byte the published picture; figure/platforms_90_2.png byte for byte the published picture; the element texts: figure/elements.tsv: identical to the pack's build/elements.tsv (the same bytes); the checks exited 0: CHECK PASS 279 elements / CONTROL PASS: 2 of 2 changes reported (`posted/platforms_90/REPRODUCE.md`, `posted/platforms_90/RUN.txt`).
- `posted/places_68/`: the trial at this place (copies of the draft of release analysis-v1.4 and of release data-v1.2): the command exited 0; figure/places_68.png byte for byte the published picture; the element texts: figure/elements.tsv: identical to the pack's elements.tsv (the same bytes); the checks exited 0: CHECK PASS 161 elements / CONTROL PASS: 2 of 2 changes reported (`posted/places_68/REPRODUCE.md`, `posted/places_68/RUN.txt`).
- `posted/quote_card_facebook/`: the trial at this place (copies of the draft of release analysis-v1.4 and of release data-v1.2): the command exited 0; figure/quote_card_facebook.png byte for byte the published picture; the element texts: the build writes no elements.tsv: the card's strings are those of build/inputs/card_spec.json, which check_figure.py compares with elements.tsv; the checks exited 0: CHECK PASS 29 elements / CONTROL PASS: 2 of 2 changes reported (`posted/quote_card_facebook/REPRODUCE.md`, `posted/quote_card_facebook/RUN.txt`).
- the Samantha Power cards, `posted/power_cards/`: the trial at this place (copies of release analysis-v1.4 and of release data-v1.2): the command exited 0; 10 of the 10 HTML cards and the element table byte for byte those of build power-v10; 11 of the 11 pictures byte for byte the pack's (the pictures as posted, with their long image); the checks exited 0: CHECK PASS 259 elements / CONTROL PASS: 3 of 3 changes reported / RECOUNT AGREES / CHECKS PASS (`posted/power_cards/REPRODUCE.md`, `posted/power_cards/RUN.txt`).
- `posted/monitoring_67/` (the monitoring figure, 67 activities, two images): the trial at this place (copies of release analysis-v1.5 and of release data-v1.2, made read-only, under env -i): the command exited 0; both pictures (`monitoring_67_1.png`, `monitoring_67_2.png`) came out byte for byte those of this folder; 6 of the 6 outputs REPRODUCE.md lists with a sha256 have it; nothing in the copies of the two repositories was written or changed; the checks exited 0: CHECK PASS 379 elements / CONTROL PASS: 2 of 2 changes reported. (`posted/monitoring_67/REPRODUCE.md`, `posted/monitoring_67/RUN.txt`).
- `posted/messaging_61/` (the messaging figure, 61 activities, two images): the trial at this place (copies of release analysis-v1.5 and of release data-v1.2, made read-only, under env -i): the command exited 0; both pictures (`messaging_61_1.png`, `messaging_61_2.png`) came out byte for byte those of this folder; 6 of the 6 outputs REPRODUCE.md lists with a sha256 have it; nothing in the copies of the two repositories was written or changed; the checks exited 0: CHECK PASS 363 elements / CONTROL PASS: 2 of 2 changes reported. (`posted/messaging_61/REPRODUCE.md`, `posted/messaging_61/RUN.txt`).
