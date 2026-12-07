# Fields

## row_tests.tsv
`uid`, `doc_id`, `page` as in the data repository's `rows.tsv`; `tests` (`T1` to `T6`, see `TESTS.md`), `tests_why` (which quoted words show each
test), `attribution` (for `T3`: whether the audience is told USAID or the U.S. government is behind the messaging: `shown`, `not_shown`,
`not_stated`), `tests_unclear` (tests the first reader considered and could not decide; kept as a column, so rows with only an
undecided test are listed too).

## activities/activities.tsv
`activity_id`, `label`, the strongest grade, a grade and a fit for each test the activity meets (`plain`, `strained`, `split`), countries,
counterparts, USAID units, documents, rows, amounts and awards as printed, where its quotations stand, `added_2026_12_07`, `umbrella_of`
(for a program described as a whole: the ids of its named parts, which are activities of their own and are counted too) and `part_of`
(for such a part: the ids of the programs it belongs to).
`activities/activity_rows.tsv` lists the rows behind each activity; `activities/activity_fit.tsv` every fit with whose judgments it rests on.
