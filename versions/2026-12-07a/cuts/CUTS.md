# Cuts of the catalogue: version 2026-12-07a (built 1:05 AM CST on December 7, 2026; the figure posted that morning)

Built by scripts/build_cuts.py from catalogue_activities.tsv (sha256 b9125ab17c652fc9), catalogue_rows.tsv
(9f64a4b07f9ba7ed) and the adjudicated rows of the same version (9938b0a77b257825).
This version holds 410 activities that meet at least one of the six tests, from 4458 rows (756 with a test).
Two further readings were under way when these tables were built; the next version will hold more activities, so every count here is
a count of this version. The administration chose which files to post: nothing here is a share of USAID's work or budget.

## places.tsv
Rule: each activity is counted once under every place its rows name (the row field `country`: countries or regions the document
prints as where the activity takes place or whom it concerns), after data/cuts/place_mapping.tsv joins spellings. An activity that
names two countries is counted under each, so the lines add up to more than 410. Kinds: `country` and `territory` (58 lines;
parts of a country, such as Crimea and Donbas, are counted under the country); `region`; `group not named by country`; `global`;
`none` = no place named (132 activities). 248 of the 410 activities name at least one country or territory.
Columns T1 to T6: how many of the place's activities meet each test. `strongest_grade_*`: the activity's strongest grade.
Say: "countries named in the quoted passages", "activities documented in the posted files". Do not say: USAID's presence, programs or
spending in a country; regions, "global" and "no place named" are not countries. The United States line holds activities whose rows
say they concern the United States; it is not the same as the U.S.-audiences test.

## overlaps.tsv
Rule: an activity meets a test when the catalogue gives it a grade under that test. "Both": the same activity carries both tests
(not necessarily in the same passage). These rest on the fields that were checked most (two final readers per activity and test).

## platforms.tsv
Rule: among the 51 activities under the platforms test, a company is counted when its name (or a product of it) stands in the
quoted words (the row's main quotation, matched as printed) of one of the activity's rows that carry that test. An activity naming two companies is counted under each. This shows
which company the quoted passage names, not what the company did.

## kinds.tsv
Rule: every adjudicated row (4458 rows in 444 documents; 170 documents have a row with a test) by its activity code (the code
given by the reader who wrote the row: the first reader for most, the auditor for rows the audit added; each row was checked by a
second or third reader). `rows_with_a_test` and T1 to T6 count rows, not activities: the
same activity appears in many rows, so use these for what the files are about, and the catalogue's activity counts for how many
distinct things meet a test.

## Check of these tables
An independent recount (data/postchecks/cuts_2026-12-07a/checker/) recomputed every cell from the pinned files with its own script, from
the rules above: 1,205 cells compared, no difference from these tables. It was given a copy with four cells and one mapping line
changed on purpose and reported exactly those five. It judged the other 87 lines of the place mapping right. This file's wording of
two rules was made more exact after its report (the earlier text is kept as CUTS.v1.md); no number changed.
