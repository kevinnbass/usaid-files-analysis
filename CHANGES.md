# Changes

## v1.3 (2026-12-08)
- README.md, FIELDS.md and TESTS.md corrected after an independent check of every statement of the published texts against the
  tables (the statements it found not to hold, the figures planted to test it left out, are in `method/checks/readme_check_findings.tsv`,
  each with its disposition in `method/checks/readme_check_dispositions.tsv`). In "How it was made": step 1 now says that the referee
  (a third reader) took only the rows the second reader disputed or added; step 2 who marked and checked the tests; step 4 that the
  entries resting only on passages added later take their fit from those passages' readers, that the 8 labels the
  compiler reworded after their check were checked again as they stand (wave l4, 2026-12-08: 6 found faithful,
  2 objections, each answered in `method/checks/labelcheck_dispositions.tsv`, disposition: rejected), and that
  "every element" means the two main figures; step 5 is counted on one base, the 1060 tests the first two readers left
  undecided, with every reason a test was left out and the tests that need a third quotation (release v1.2, commit 2fca7ab8cb4fc22bb7a9b9a0206283ceab337816 of
  this repository, printed 748 and 507 tests left out: 748 is the 1060 less all 312 tests
  added, 4 of which were from outside the 1060, and 507 is the 1060 less the
  553 tests with an `added` or `not added` line in `method/checks/doubt_dispositions.tsv`, 24 of which were
  from outside the 1060); step 6 says how many proposed rows both auditors found to repeat a recorded row; step 7 says that
  no reader marked a passage as saying an audience was kept from knowing and that no known case of that kind was tested, and how many
  of the checked amounts stand on rows that in the end carry no test. Opening: nothing here measures what the public knows or thinks
  of these activities (the poll table does hold questions on USAID itself). Limits: the plain-fit entries that rest on the compiler's
  ruling, the nearest poll questions, and who found each struck-through withdrawal. "What is here": which figures have a claim
  table, where the rule of `cuts/amounts.v2.tsv` is, and which files of `versions/` are frozen outputs and which were added beside
  them. FIELDS.md explains `attribution_of_messaging`, `merge_status` and `build`, and who wrote the undecided tests; TESTS.md points
  to the reading contract in the data repository. `figures/README.md`: two sentences (what the figures are drawn from; where the
  models of their checkers are listed).
- Then a second check of the corrected texts (2026-12-08; lane wave rc2 in `method/models.tsv`; the statements it found not to hold,
  the figures planted to test it left out, are in `method/checks/readme_check2_findings.tsv`, each with its disposition in
  `method/checks/readme_check2_dispositions.tsv`). README.md: the element tables of the two main figures list every text, bar, cell
  and number but not the axis ticks and the axis title; step 6 counts the hidden passages as 139 entries of
  128 distinct passages; a new limit, "Planted faults and hidden passages", says where the keys of the planted faults
  and of the hidden passages are and that the lane folders and the readers' own reports are kept by the author outside the two
  repositories. FIELDS.md: the values of `quotations_stand_in`. `figures/README.md`: which main figure shows every activity and which
  the plain fits, how many elements name their source, and which records of the figures' checks are kept by the author outside this
  repository. The v1.2 entry below now says that 5 of the figures have a claim table (it said every one had) and which
  data release that version pinned.
- Then a third check (2026-12-08; lane wave rc3 in `method/models.tsv`; its findings in `method/checks/readme_check3_findings.tsv`, each
  with its disposition in `method/checks/readme_check3_dispositions.tsv`). `method/keys/` added: the keys and scores of the checks
  whose planted faults or hidden passages the texts of the two repositories count (the first audit of the rows and its re-run, the
  referee, the third reading's hidden passages, the field check's known items, and the false lines planted in the copies of four
  topic figures' tables), with `method/keys/README.md` (what each file is, which script scored it, and the command that recounts each
  stated count) and `method/scripts/recount_keys.py`; README.md says so in "What is here", in step 6 and in its limit "Planted faults
  and hidden passages", and `figures/README.md` in its account of the checks. FIELDS.md: a `single row` activity has one row when
  first counted (293 at the first count, 15 of which gained rows on 2026-12-07; 178 new on
  2026-12-07). `figures/README.md`: which claim tables give the activity, row, document and page behind each claim and which the table
  cell. This entry now gives each known error of a frozen file as the statement should read, says how release v1.2 counted the tests
  left out, and where its pin can be read.
- Released before its last check: the statements of this release that were changed after the third check, and the new texts `POSTED.md` and `method/keys/README.md`, were
  still with an independent reader when the release went out (2026-12-08). What that check finds, with a disposition for each
  finding, enters the next release.
- 16 row grades were judged again by two readers (waves u4 and u4b, 2026-12-08): 14 stand and 2 change
  in the next version (`method/checks/doubt_dispositions.tsv`). No grade of this release changes.
- `DATA_PIN.txt` now names data release data-v1.2.
- `method/models.tsv` now lists every reader and checker: the figure-check rounds k, l and m, the two amount-scope readers, the
  independent readers of the topic figures' claim tables, the recounts of the cut tables, the page-image check of second quotations
  (wave v3), the checks of 2026-12-08 (the README checks among them: lane waves rc2 and rc3), and the project session itself (the
  compiler, named the supervisor in the tables).
- `method/checks/ocr_quote_checks_quote2.tsv` added: the second quotations of rows with a test that stand only in OCR text, compared
  with the page image (wave v3); every one was found exact. `method/scripts/check_objection_dispositions.py` added: it shows that
  every objection of the final, label and doubt checks, and every figure-check lane with findings, has a written disposition (the
  supervisor added the missing lines to `labelcheck_dispositions.tsv`, `doubt_dispositions.tsv` and `figcheck_dispositions.tsv`).
- No row, document, text, activity or count of the catalogue changed; no table of version 2026-12-07c and no file of version
  2026-12-07a changed.
- Known errors in frozen files (the files of version 2026-12-07c are kept as built; the errors are listed here, each with the
  statement as it should read):
  - `cuts/CUTS.md`, kinds.tsv: "(the code given by the reader who wrote the row: the first reader for most, the auditor for rows the
    audit added; each row was checked by a second or third reader)" should read "(the code given by the reader who wrote the row:
    the first reader for most, the auditor for rows the audit added, the third reader for the 33 rows of the third
    reading; the referee changed 2 of the codes; each row was checked by another reader: the second reader or the
    referee, and for the rows of the third reading its two auditors)".
  - `cuts/CUTS.md`, places.tsv: "after data/cuts/place_mapping.tsv joins spellings" should read "after
    `method/checks/place_mapping.tsv` joins spellings" (where the table stands in this repository).
  - `cuts/CUTS.md`: "and the adjudicated rows of the same version (7486e7daabe4f404)" should read "and the adjudicated rows of the
    same version (7486e7daabe4f404; that file, the project's rows with their test fields, is in neither repository: its neutral
    fields are the data repository's `rows.jsonl`, its test fields this repository's `row_tests.tsv`)".
  - `cuts/CUTS.md`: "a third reader still missed about one known passage in five" should read "the lanes of the third reading did not
    find 29 of the 139 passages hidden from them (128 distinct passages; the key and the score:
    `method/keys/r1_key.tsv`, `method/keys/r1_score.tsv`)".
  - `cuts/ERRATA.md`: "on 18 lines the amount and the words saying what it is for stand on another page of the same
    document (the row's second quotation)" should read "on 18 lines the amount and the words saying what it is for stand
    on another page of the same document: on 16 the page of the row's second quotation, on 2
    (`x1_20-001`, `x1_33-053`) the next page, where the row has no second quotation".
  - `cuts/ERRATA.md`: "Found when a figure was being drawn from the table." should read "The compiler found it when a figure was being
    drawn from the table (the compiler's account; its record, the project's notes on the amounts figure, is kept by the author
    outside the repositories)."
- `posted/` and `POSTED.md` added (2026-12-08): the pictures the author posted that were not in this repository, as posted, each with
  `elements.tsv` and `claims.tsv`: the platforms test on version 2026-12-07c (two images; `figures/platforms/` is the earlier figure,
  on version 2026-12-07a), every place the activities name on version 2026-12-07c (`figures/map/` is the earlier one), and a card of
  four quotations. `POSTED.md` lists each post of 2026-12-07 with the file of this repository its picture shows and how the match was
  measured. The scripts that drew the figures, their inputs and directions to rebuild each picture are not in this release; they
  follow in the next one.
- Known errors in posted figures (a picture stays as it was posted; the error is listed here): five strings in the element tables
  of two topic figures call a document "a draft" where neither its posted title nor any of its pages gives a basis for the word (two
  readers judged the status of each file separately and both found none):
  - `figures/georgia_timeline/`: "(a draft primer, p. 4)", "Primer: Regional Best Practices (a draft), p. 4", "A draft primer that
    prints no date of its own" and "Primer: Regional Best Practices (a draft), pp. 3-4" should each read without the word (the
    document is the primer "Primer: Regional Best Practices").
  - `figures/amounts/`: "Possible Questions and Answers: Kenya Ad Pilot IRC Presentation, p. 4, a draft" should read without "a draft".

## v1.2 (2026-12-07)
- `figures/` added: 7 closer views on single questions (places, overlapping tests, platforms, Georgia and Ukraine in order,
  USAID's own image, the amounts the documents print), each with a table of every element on it and, for 5 of them, a
  table of every claim; `figures/README.md` says which frozen version each is drawn on and how it was checked. Five are drawn on version 2026-12-07a, two on 2026-12-07c.
- The README now shows the plain-fit figure first, then the figure of all activities.
- `versions/2026-12-07a/ERRATA.md` and `versions/2026-12-07a/programs_and_parts.tsv` added: the figure of that version counts programs
  described as a whole and also each of their named parts, and its footer does not say so (from version 2026-12-07c on the figures do).
  No file of that version is changed.
- In this release (commit 2fca7ab8cb4fc22bb7a9b9a0206283ceab337816 of this repository) `DATA_PIN.txt` named data release data-v1.1 and the sha256 of its
  MANIFEST.sha256, dde2b0a36abad7a5c2b48d4dcb4f0107d3b6d9c4882e65a3096c57dd98e3ab8e (commit 84a30e9c9421644987951cd25decfb30335ee373 of the data repository; that release added the files for querying and
  changed no document, page text or row: the data repository's CHANGES.md, v1.1).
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
