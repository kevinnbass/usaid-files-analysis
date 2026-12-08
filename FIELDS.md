# Fields

## row_tests.tsv
`uid`, `doc_id`, `page` as in the data repository's `rows.tsv`; `tests` (`T1` to `T6`, see `TESTS.md`), `tests_why` (which quoted words show each
test), `attribution` (for `T3`: whether the audience is told USAID or the U.S. government is behind the messaging: `shown`, `not_shown`,
`not_stated`), `tests_unclear` (tests the reader who wrote the row considered and could not decide: the first reader on rows whose `uid`
begins `x1_` (866 rows), the second reader on the rows it added, whose `uid` begins `x2_` or `x2b_`
(91 rows); kept as a column, so rows with only an undecided test are listed too).

## activities/activities.tsv
`activity_id`, `label`, the strongest grade, a grade and a fit for each test the activity meets (`plain`, `strained`, `split`), countries,
counterparts, USAID units, documents, rows, amounts and awards as printed, `attribution_of_messaging`, where its quotations stand
(`quotations_stand_in`: where the quotations of its rows stand: text layer, OCR of page image, machine transcript of video segment or spreadsheet sheet, with the number of rows), `merge_status`, `build`, `added_2026_12_07`,
`umbrella_of` (for a program described as a whole: the ids of its named parts, which are activities of their own and are counted too) and
`part_of` (for such a part: the ids of the programs it belongs to).
- `attribution_of_messaging`: for an activity under the messaging test (`T3`), how many of its rows carrying `T3` have each value of
  `attribution` (see `row_tests.tsv`), for example `not_stated 2; shown 1`; empty when no row of the activity carries `T3`.
- `merge_status`: how the activity's rows came together: `single row` (one row when first counted: 293 at the first count (version 2026-12-07a), 15 of which gained rows on 2026-12-07 (`added_2026_12_07` `gained rows`), and 178 new on 2026-12-07 (`new activity`); 471 activities); `as consolidated` (rows grouped by the consolidation readers and kept by the merge audit; 131 activities); `merged by the supervisor` (two activities joined by the supervisor where the documents show they are one, see `activities/pairs_kept_apart_or_merged.tsv`; 7 activities); `split_by_audit` (a row the merge audit took out of an activity; an activity of its own; 1 activity).
- `build`: `final` when the catalogue was built with nothing open (the project's gate on unchecked items passing, no pair of activities
  awaiting a merge decision, every activity-and-test entry settled by the final check), otherwise `DRAFT` with the reason; here `final` 610.
`activities/activity_rows.tsv` lists the rows behind each activity; `activities/activity_fit.tsv` every fit with whose judgments it rests on.
