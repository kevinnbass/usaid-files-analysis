# Cuts of the catalogue: version 2026-12-07c (built 2026-12-07T19:00:19Z, with the additions of two further readings, the struck-text check, and programs and their parts marked)

Built by scripts/build_cuts.py from catalogue_activities.tsv (sha256 e1d9857b677701cc), catalogue_rows.tsv
(e0c249ea1603527b) and the adjudicated rows of the same version (7486e7daabe4f404).
This version holds 610 activities that meet at least one of the six tests, from 4491 rows (1039 with a test).
This version takes in two further readings made after the first version (the tests a first reader had left undecided, judged
by later readers; a third reading of every page) and the field check of `attribution` and printed amounts. Every count here is a
count of this version; a third reader still missed about one known passage in five, so the files hold more than any version lists. The administration chose which files to post: nothing here is a share of USAID's work or budget.
**Programs and their parts.** 11 of the 610 activities are programs described as a whole (for example a four-country campaign program); their 45 named parts (for example each country's campaign) are separate activities and are also counted. Without the 11 programs there would be 599.

## places.tsv
Rule: each activity is counted once under every place its rows name (the row field `country`: countries or regions the document
prints as where the activity takes place or whom it concerns), after data/cuts/place_mapping.tsv joins spellings. An activity that
names two countries is counted under each, so the lines add up to more than 610. Kinds: `country` and `territory` (68 lines;
parts of a country, such as Crimea and Donbas, are counted under the country); `region`; `group not named by country`; `global`;
`none` = no place named (236 activities). 327 of the 610 activities name at least one country or territory.
Columns T1 to T6: how many of the place's activities meet each test. `strongest_grade_*`: the activity's strongest grade.
Say: "countries named in the quoted passages", "activities documented in the posted files". Do not say: USAID's presence, programs or
spending in a country; regions, "global" and "no place named" are not countries. The United States line holds activities whose rows
say they concern the United States; it is not the same as the U.S.-audiences test.

## overlaps.tsv
Rule: an activity meets a test when the catalogue gives it a grade under that test. "Both": the same activity carries both tests
(not necessarily in the same passage). These rest on the fields that were checked most (two final readers per activity and test, or for a test that rests only on passages added after the first version, the two or three readers of each such passage).

## platforms.tsv
Rule: among the 90 activities under the platforms test, a company is counted when its name (or a product of it) stands in the
quoted words (the row's main quotation; names matched whatever their case, "Meta", "FB" and "Alphabet" only as capitalised) of one of the activity's rows that carry that test. An activity naming two companies is counted under each. This shows
which company the quoted passage names, not what the company did.

## kinds.tsv
Rule: every adjudicated row (4491 rows in 444 documents; 206 documents have a row with a test) by its activity code (the code
given by the reader who wrote the row: the first reader for most, the auditor for rows the audit added; each row was checked by a
second or third reader). `rows_with_a_test` and T1 to T6 count rows, not activities: the
same activity appears in many rows, so use these for what the files are about, and the catalogue's activity counts for how many
distinct things meet a test.

## audience.tsv
Rule: the 214 activities under the messaging test (T3), by what the `attribution` field of their rows that carry T3 says
(454 such rows; 371 of them were read for it by two readers of the field check, waves fw1 and fw1b, a third where they
differed; for the other 83, rows that gained T3 at the doubt check, it is what that check's readers gave): `told` when
any of those rows is `shown` (the audience is told USAID or the U.S. government is behind the messaging); `said to be hidden` when any
is `not_shown` (the document says or plans that the audience is not told) and none is `shown`; else `not stated`. Columns: the
activity's strongest grade under T3. The line between `told` and `not stated` is a reader's judgment of what the page says; `not
stated` means the page does not say, not that the audience was kept from knowing.

## amounts.tsv
Rule: one line per row with a test whose printed amount the field check judged to stand on its page (110 rows; 2 more,
whose amount the readers did not find as printed, are left out: x1_06-066, x1_06-068): the activity, the row, the document and
page, the amount as printed, the document's own words for what it is for, and the readers' scope: `this activity` (88),
`part` of it (9), the budget of a `larger program or award` the activity sits in (11), `unclear`
(2). A list, not a total: amounts are of different kinds and years; lines marked larger are the budget of a program or award
the activity sits in. No sum and no ranking is given.
