# USAID Files: an analysis under six tests

The six tests are the author's choice of what to look for in these files; they were written into the reading contract before the rows were written (`TESTS.md`). Meeting a test describes what a document shows; it is not a finding that an activity was improper, and nothing here measures what the public believes about USAID.

An analysis of the 459 files that usaid.gov posted as the "USAID Files" (batch 1, 248 files; batch 2, 211 files), built on the
structured rows of the data repository (https://github.com/kevinnbass/usaid-files-data; the exact data release is pinned in `DATA_PIN.txt`). It asks of every row whether
its quoted words show any of six stated tests (`TESTS.md`), groups the rows that do into distinct activities, and checks every step.
Frozen outputs: version 2026-12-07c (built 2026-12-07T19:00:19Z, with the additions of two further readings, the struck-text check, and programs and their parts marked); the earlier version 2026-12-07a is kept as it was in `versions/2026-12-07a/` (with a note on its figures beside it, `versions/2026-12-07a/ERRATA.md`).

Version v1.2. Compiled by Kevin Bass (@kevinnbass). Corrections are welcome as issues: name the row (`uid`) or activity and the page.

## The figures

![The USAID Files plainly document 363 activities, most of kinds that polls on foreign aid do not name](figure/usaid_files_figure_plain_fit.png)

The lead figure counts only the 363 activities that the readers judged a plain fit under at least one test. The second counts all 610, including the 247 that are only a strained or split fit (see Limits, "Fit"):

![The USAID Files document 610 activities, most of kinds that polls on foreign aid do not name](figure/usaid_files_figure.png)

Every element of both is listed in `figure/`. 7 closer views on single questions (places, overlapping tests, platforms, Georgia and Ukraine in order, USAID's own image, the amounts the documents print) are in [`figures/`](figures/README.md), each with a table of every element and claim on it.

## What is here
| path | what | size |
|---|---|---|
| `TESTS.md` | the six tests | |
| `row_tests.tsv` | the test fields of every row that carries a test or that the first reader marked undecided | 1575 rows (1039 with a test) |
| `activities/` | rows with a test grouped into distinct activities, each with its tests, grades and fit | 610 activities |
| `CATALOGUE.md` | the activities by test, each with its quotation, document and page | |
| `figure/` | both figures, their tables and every element of each | |
| `figures/` | closer views on single questions, each with its claim table (`figures/README.md`) | 7 figures, 8 pictures |
| `cuts/` | big-picture tables of this version (`cuts/CUTS.md` gives each counting rule) | |
| `baseline/polls.tsv` | what polls ask Americans about foreign aid | 178 lines |
| `versions/` | the frozen outputs of each version, byte for byte | 51 files |
| `method/` | the contracts, check tables, dispositions and scripts of every step after the rows | |

## The six tests
| code | test | activities | paid for | done | proposed | discussed |
|---|---|---|---|---|---|---|
| `T1` | Asking platforms to remove, restrict or flag content | 90 | 15 | 33 | 37 | 5 |
| `T2` | Monitoring what people, pages and outlets say | 235 | 92 | 52 | 79 | 12 |
| `T3` | Paid or unattributed messaging to shift what audiences believe | 214 | 92 | 37 | 82 | 3 |
| `T4` | Support to political actors abroad | 49 | 26 | 8 | 12 | 3 |
| `T5` | Promoting USAID's own image | 141 | 24 | 47 | 64 | 6 |
| `T6` | Reaching or concerning audiences in the United States | 30 | 0 | 11 | 11 | 8 |

610 distinct activities meet at least one test. An activity that meets two is counted under both. 363 of the 610 are a plain fit under at least one test.

## How it was made
1. **Rows.** The rows of the data repository, each with an exact quotation re-found on its page by script, and checked by a second and a third reader.
2. **Tests.** The reader who wrote each row also marked the tests its quoted words show; the second reader and the referee checked them.
3. **Activities.** Rows with a test were grouped into distinct activities; two rows were treated as one activity only when the documents show it (same named program, country and period); pairs not proven so were kept apart.
4. **Final checks.** Every activity under every test was judged against the pages by two more independent readers (test shown, grade right, plain or strained fit); every label and every element of the figures was checked by a reader that did not write it. Every objection has a written disposition (`method/checks/`).
5. **Undecided tests (the doubt check).** The first reader had marked 1060 tests on rows as considered but undecided. Each was judged against the page by two separate readers (50 reader lanes in all, with tests whose answer was known mixed in both ways), a third where the two differed, and two more for a follow-up set. 312 tests were added, on 302 rows. 748 were left out: 507 because no reader found the test shown, 107 because the readers decided it was not shown, 132 because the words that showed it stood outside the row's quotations and not every reader called the fit plain (the project's rule), and 2 withdrawn by the supervisor after four readers split two and two (`method/checks/doubt_dispositions.tsv`).
6. **Third reading.** A third reader read every page again (3315 pages) for passages that meet a test and stand in no row, and two auditors judged each of the 45 rows it proposed that were not passages already recorded; 34 were accepted and 1 later withdrawn, so 33 stand in `rows.jsonl`. To measure what it still misses, 139 known passages were hidden from the third readers; they found 110 again by the same passage. The catalogue is therefore not a complete list of what the files contain.
7. **Field check.** Two more readers checked the `attribution` of every row under the messaging test that was not added by the doubt check (371 rows: 66 `shown`, 305 `not_stated`; 56 changed from the first reading) and every printed amount on a row with a test (121 amounts: 119 found as printed, of which 96 are for what the passage records, 10 for a part of it, 11 the budget of a larger program or award, 2 unclear). Those scopes are relative to the passage, not to the catalogue activity a line is listed under; two further readers judged each of the 110 listed amounts relative to its catalogue activity (`cuts/amounts.v2.tsv`, `cuts/ERRATA.md`: 72 own total, 14 part, 9 rate, 8 own, one of several figures, 6 larger, 1 unclear; 105 the same from both readers, 5 decided by the supervisor). The line between "told" and "not stated" is a judgment of what the page says; no page says an audience was kept from knowing.

No person has read all 459 files. The readers and checkers were language models (`method/models.tsv`); the safeguards are exact quotations re-found by script, independent readings, planted faults to measure what a checker misses, and tables in which every change keeps what it replaced.

## Limits
- **Selection.** The administration chose which files to post. Nothing here is a share of USAID's work or budget.
- **What a document shows is not what happened.** A draft or proposal is graded *proposed* even where another document shows the thing was done.
- **Counts are activities, not dollars.** `cuts/amounts.tsv` lists amounts; it is a list, not a total.
- **Public opinion.** No poll found asks Americans about these activities; `baseline/polls.tsv` shows what polls do ask.
- **Fit.** 363 of the 610 activities are a plain fit under at least one test; 247 are only a strained or split fit (`activities/activity_fit.tsv`).
- **Possible duplicates.** 235 pairs of activities that may be one activity were kept apart because the documents do not prove it; if every such pair were one, there would be 391 activities (`activities/pairs_kept_apart_or_merged.tsv`).
- **Struck-through text.** Every row was checked by script for quoting words the document shows struck through (23 quotations of 22 rows contain such a word); for this reason 1 added row was withdrawn (kept off the table) and 1 added test was withdrawn (`method/checks/struck_text_hits.tsv`, with the decision on each).
- **Programs and their parts.** 11 of the 610 activities are programs described as a whole (for example a four-country campaign program); their 45 named parts (for example each country's campaign) are separate activities and are also counted. Without the 11 programs there would be 599.

## Licence
Tables, text, catalogue and figures: CC BY 4.0. Scripts: MIT. Full terms: `LICENSE.md`.
Scripts not included because they are tied to the accounts and paths of the machine they ran on: `build_release.py`, `driver_c1.sh`, `driver_c2.sh`, `driver_doubt_chain.sh`, `driver_doubt_pool.sh`, `driver_lane.sh`, `driver_r1_wave.sh`, `driver_x1.sh`, `driver_x2.sh`, `driver_x2b.sh`, `driver_x3.sh`, `pick_home.py`, `record_models.py`, `wait_lanes_snapshot.py`.
