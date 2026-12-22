# USAID Files: an analysis under six tests

The six tests are the author's choice of what to look for in these files; they were written into the reading contract before the rows were written (`TESTS.md`). Meeting a test describes what a document shows; it is not a finding that an activity was improper, and nothing here measures what the public knows or thinks of these activities.

An analysis of the 459 files that usaid.gov posted as the "USAID Files" (batch 1, 248 files; batch 2, 211 files), built on the
structured rows of the data repository (https://github.com/kevinnbass/usaid-files-data; the exact data release is pinned in `DATA_PIN.txt`). It asks of every row whether
its quoted words show any of six stated tests (`TESTS.md`), groups the rows that do into distinct activities, and checks every step.
Frozen outputs: version 2026-12-07c (built 2026-12-07T19:00:19Z, with the additions of two further readings, the struck-text check, and programs and their parts marked); the earlier version 2026-12-07a is kept as it was in `versions/2026-12-07a/` (with a note on its figures beside it, `versions/2026-12-07a/ERRATA.md`).

Version v1.12. Compiled by Kevin Bass (@kevinnbass). Corrections are welcome as issues: name the row (`uid`) or activity and the page.

**For agents.** `AGENTS.md` gives the route from the data repository's rows to every table and picture here: for each step the files it reads and writes, the command that rebuilds or checks it and the line that command ends with, the software each needs, what not to conclude, and how to cite a row.

## The cards on this branch

This branch, `meta-cards`, holds twenty-two folders of cards drawn from the same files, ahead of the release that lists them. Each shows its cards, the claims behind them with file and page, and a check. Newest first:

- [Notes of USAID's staff on social media companies, September 7, 2023: let platforms and partners talk directly, "so we are not part of the conversation", nine weeks after a judge's order that named outside groups](posted/usaid_so_we_are_not_part_of_the_conversation/)
- [The same chart in a USAID report, July and August 2023: "Content Moderation" became "Trust & Safety Strengthening", and the count of the old words went from 8 to 0, with the emails in which the staff chose the name](posted/usaid_new_name_for_content_moderation/)
- [USAID's "only independent news outlet" in Libya was a Facebook page of the BBC's charity, with money from USAID, and in the charity's own words "funded entirely by our donors"](posted/bbc_charity_facebook_page_libya/)
- [Samantha Power's script for a closed USAID meeting on information integrity, July 23, 2024: the work was "under the microscope", and USAID would make it "easier, more effective, and more enduring"](posted/usaid_guide_launch_july_2024/)
- [At least one of eight selected names is in 69 of the 459 files](posted/usaid_names/)
- [The question on the trusted list from the Moldova mission, and what the files print before and after it](posted/moldova_list_card/)
- [Migrant caravans on a list of asks for Meta, and the line USAID's own General Counsel drew](posted/guatemala_migrants_card/)
- [USAID staff write to their contacts at Facebook and Google for two groups that work in Belarus, and the contacts take it up](posted/belarus_partners_card/)
- [The "Washington Post Test": what a USAID notes file says about writing things down](posted/hygiene_notes_card/)
- [In 2022 USAID's CMC Director wrote to a new colleague: "We run the USAID relationship with DOD"](posted/defense_cards/)
- [In 2022 USAID's Director of Security wrote of bringing on an analyst "to help bring in IC products/information into the Agency"](posted/security_cards/)
- [In 2024 USAID wrote its own staff a rule: they "cannot publicly or privately pressure a social media company"](posted/platforms_cards/)
- [An undated USAID draft: Twitter was seen as a relatively good performer on trust and safety "until new leadership cut most of its trust and safety staff."](posted/twitter_card/)
- [USAID's own files hold 229 checked passages on State's Global Engagement Center, 2020 to 2024](posted/gec_cards/)
- [2020 to 2024: 42 passages about USAID and the GEC working with each other or passing each other information; 6 passages about USAID guarding its ground from the GEC](posted/gec_kinds_card/)
- [10 White House and NSC staff of 2021 to 2024 speak in USAID's files. One NSC official holds 25 of the 52 passages.](posted/white_house_people_cards/)
- [National Security Council staff, 2021 to 2024, in their own e-mails: Ethiopia, Twitter, YouTube, Anthropic](posted/white_house_own_words_cards/)
- [The National Security Council keeps turning up in USAID's papers on disinformation](posted/white_house_cards/)
- [USAID asked Danny Rogers of GDI to give a talk for the agency. At the talk, on Breitbart News: "they're certainly on our radar ... as a high-risk outlet". Then GDI proposed "Defund" for media in Moldova, Zambia and Armenia](posted/gdi_cards/)
- [USAID and Meta, 2022 to 2023: an offer on content moderation, lists for Meta, and questions on who monitors content](posted/meta_cards/)
- [The Administrator asked "Whatever happened to NSM?" The answer, drafted by Vera Zakem of USAID: the draft NSM "failed to square the challenges of domestic vs. foreign disinformation"](posted/nsm_answer_oct_31_2022/)
- [Vera Zakem of USAID, October 7, 2022: "we need to get through the midterms without any leaks!"](posted/midterms_email_oct_7_2022/)

What the branch changes in the repository's own checks is in [posted/meta_cards/AHEAD_OF_RELEASE.md](posted/meta_cards/AHEAD_OF_RELEASE.md).

## The figures

![The USAID Files plainly document 363 activities, most of kinds that polls on foreign aid do not name](figure/usaid_files_figure_plain_fit.png)

The lead figure counts only the 363 activities that the readers judged a plain fit under at least one test. The second counts all 610, including the 247 that are only a strained or split fit (see Limits, "Fit"):

![The USAID Files document 610 activities, most of kinds that polls on foreign aid do not name](figure/usaid_files_figure.png)

Every text, bar, cell and number of both is listed in `figure/` (`figure_elements_plain_fit.tsv`, 83 elements; `figure_elements.tsv`, 83 elements), except the axis ticks and the axis title ("distinct activities"). 7 closer views on single questions (places, overlapping tests, platforms, Georgia and Ukraine in order, USAID's own image, the amounts the documents print) are in [`figures/`](figures/README.md), each with a table of every element on it and, for 5 of them, a table of every claim.

## What is here
| path | what | size |
|---|---|---|
| `TESTS.md` | the six tests | |
| `row_tests.tsv` | the test fields of every row that carries a test or whose writer marked a test undecided | 1575 rows (1039 with a test) |
| `activities/` | rows with a test grouped into distinct activities, each with its tests, grades and fit | 610 activities |
| `CATALOGUE.md` | the activities by test, each with its quotation, document and page | |
| `AGENTS.md` | for an agent with only the two repositories: the route from the rows to every table and picture, each command and the line it ends with | |
| `figure/` | both figures, their tables and a table of the elements of each (every text, bar, cell and number; not the axis ticks and axis title); the pack that rebuilds and checks them (`figure/REPRODUCE.md`, `figure/build/`, `figure/check_figure.py`) | |
| `figures/` | closer views on single questions, each with a table of its elements, for 5 of them a claim table, and the pack that rebuilds and checks it (`figures/README.md`) | 7 figures, 8 pictures |
| `posted/`, `POSTED.md` | the pictures the author posted that are not among the topic figures (by the author's record, the platforms figure's second image was not attached to its post), each with a table of its elements, a claim table and the pack that rebuilds it; among them the ten Samantha Power cards with their long image (`posted/power_cards/`, with the audits of the cards in `checks/` and card 10 corrected in `corrected/`); also `posted/monitoring_67/` (the monitoring figure, 67 activities, two images); also `posted/messaging_61/` (the messaging figure, 61 activities, two images); `posted/served/` the 33 pictures as X served them for the posts `POSTED.md` lists, `posted/match.tsv` their match with every PNG here; `POSTED.md` lists those posts with the file each shows (that they are all of his posts of 2026-12-06 and 2026-12-07 showing a file here, and that his post of 2026-12-08 attached the ten Power cards, rest on the author's own record) | 6 folders, 19 pictures (and 2 corrected); 33 served pictures |
| `cuts/` | big-picture tables of this version (`cuts/CUTS.md` gives each counting rule; `cuts/ERRATA.md` that of `amounts.v2.tsv`; `cuts/REPRODUCE.md` and `cuts/build/` rebuild them) | |
| `baseline/polls.tsv` | what polls ask Americans about foreign aid | 178 lines |
| `versions/` | the frozen outputs of versions 2026-12-07a and 2026-12-07c, byte for byte, with notes and corrected tables added beside them; no file of a version is changed | 51 files: 45 frozen outputs, 6 notes and corrected tables |
| `method/` | the contracts, check tables, dispositions and scripts of every step after the rows (the contracts of the final, label, figure and page-image checks stand in their maker scripts; the brief of the two amount-scope readers is not included) | |
| `method/keys/` | the keys and scores of the checks whose planted faults or hidden passages these texts count; no line of them is a finding about the documents: a planted value is false on purpose, a line of the third reading's key names a row hidden on purpose (`method/keys/README.md`, with the command that recounts each count) | 16 files and the README |

The Samantha Power cards (`posted/power_cards/`) are a reading of the pages that name one person or her office: they read no catalogue version, and the limits of the catalogue hold for them too (the administration chose the files).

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
1. **Rows.** The rows of the data repository, each with an exact quotation re-found on its page by script. Every row was checked against its page by a second, independent reader; the rows that reader disputed or added went to a third reader, the referee (the rows of the later third reading, step 6, were judged by its two auditors).
2. **Tests.** The reader who wrote a row marked the tests its quoted words show, and the second reader checked them (the referee where the two differed, and for the rows the second reader added); tests added later come from the readers of steps 5 and 6.
3. **Activities.** Rows with a test were grouped into distinct activities; two rows were treated as one activity only when the documents show it (same named program, country and period); pairs not proven so were kept apart.
4. **Final checks.** The two final readers judged every activity-and-test entry of the first count against the pages (test shown, grade right, plain or strained fit); an entry that rests only on passages added in steps 5 and 6 takes its fit from the readers of those passages (255 of the 759 entries; `activities/activity_fit.tsv`, `source`). Every label was checked by a reader that did not write it; 8 were reworded by the compiler afterwards (`method/checks/label_corrections.tsv`) and were checked again as they stand. Every element of the two main figures was checked by a reader that did not write it. Every objection has a written disposition (`method/checks/`); one line may answer several findings of one reader.
5. **Undecided tests (the doubt check).** The first two readers had left 1060 tests on 936 rows considered but undecided (99 of them on rows the second reader wrote). Each was judged against the page by two separate readers (50 reader lanes in all, with tests whose answer was known mixed in both ways), a third where the two differed, and two more for a follow-up set. Of the 1060, 308 were added, on 298 rows (1 of them later withdrawn: Limits, struck-through text), and 752 were left out: 574 because no reader found the test shown, 46 because the readers decided it was not shown (40 by two readers of three, 6 at the follow-up, where a split stays not shown), 126 because the words that showed it stood outside the row's quotations and not every reader called the fit plain (the project's rule), 4 because, though every reader called the fit plain, the words that showed them stood outside the row's quotations and the row had no free second quotation to hold them (these will be added in the next version), and 2 withdrawn by the supervisor after four readers split two and two. The same readers also judged 24 tests from outside the 1060: 23 leads of the third reading (step 6), 3 of them added, and 1 test a referee had taken off, added again. In all 312 tests were added, on 302 rows, and 311 stand (`method/checks/doubt_dispositions.tsv`).
6. **Third reading.** A third reader read every page again (3315 pages) for passages that meet a test and stand in no row. To measure what it misses, known passages were hidden from its reader lanes, 139 times in all (128 distinct passages, 11 of them hidden from two lanes); the lanes found 110 of the 139 again by the same passage under the same test (the key and the score: `method/keys/r1_key.tsv`, `method/keys/r1_score.tsv`; Limits, "Planted faults and hidden passages"). Two auditors judged each of the 45 other rows the third readers proposed: both found 8 to repeat a row already recorded; 34 were accepted (29 by both auditors, 5 by the supervisor after reading the page where they differed) and 3 rejected; 1 accepted row was later withdrawn, so 33 stand in `rows.jsonl`. The catalogue is therefore not a complete list of what the files contain.
7. **Field check.** Two more readers checked the `attribution` of every row under the messaging test that was not added by the doubt check (371 rows: 66 `shown`, 305 `not_stated`; 56 changed from the first reading) and every printed amount on a row with a test or proposed for one by the doubt check (121 amounts, 9 of them on rows that in the end carry no test because the doubt check's proposed test was not added: 119 found as printed, of which 96 are for what the passage records, 10 for a part of it, 11 the budget of a larger program or award, 2 unclear). Those scopes are relative to the passage, not to the catalogue activity a line is listed under; two further readers judged each of the 110 listed amounts relative to its catalogue activity (`cuts/amounts.v2.tsv`, `cuts/ERRATA.md`: 72 own total, 14 part, 9 rate, 8 own, one of several figures, 6 larger, 1 unclear; 105 the same from both readers, 5 decided by the supervisor). The line between "told" and "not stated" is a judgment of what the page says. No reader marked any passage as saying an audience was kept from knowing who was behind a message, and the readers were not tested on a known case of that kind.

No person has read all 459 files. The readers and checkers were language models (`method/models.tsv`); the safeguards are exact quotations re-found by script, independent readings, planted faults to measure what a checker misses, and tables in which every change keeps what it replaced.

## Limits
- **Selection.** The administration chose which files to post. Nothing here is a share of USAID's work or budget.
- **What a document shows is not what happened.** A draft or proposal is graded *proposed* even where another document shows the thing was done.
- **Counts are activities, not dollars.** `cuts/amounts.tsv` lists amounts; it is a list, not a total.
- **Public opinion.** No poll found asks Americans about activities of these kinds by name. The nearest questions ask about promoting democracy (the nearest to support for political actors abroad), bundle "a free press" with democracy, human rights and the rule of law, or concern cuts to U.S. government broadcasters such as Voice of America (as the figure's poll note says); `baseline/polls.tsv` shows what polls do ask.
- **Fit.** 363 of the 610 activities are a plain fit under at least one test; 247 are only a strained or split fit (`activities/activity_fit.tsv`). 4 of the plain-fit entries rest wholly or in part on the compiler's ruling where the readers split (their `source` names the supervisor), and 3 activities are plain only by such entries.
- **Planted faults and hidden passages.** `method/keys/` holds the keys and scores of the checks whose planted faults or hidden passages these texts count (the first audit of the rows and its re-run, the referee, the third reading, the field check's known items and the topic figures' planted lines); `method/keys/README.md` says what each file is and gives the command that recounts each count from this repository. The planted items of the final, label, field, doubt, third-reading audit and figure checks are marked in the `planted` column of their tables in `method/checks/`. The lane folders (the copies given to the readers, their findings and decisions) and the readers' own reports are not in the two repositories (the author keeps them).
- **Possible duplicates.** 235 pairs of activities that may be one activity were kept apart because the documents do not prove it; if every such pair were one, there would be 391 activities (`activities/pairs_kept_apart_or_merged.tsv`).
- **Struck-through text.** Every row was checked by script for quoting words the document shows struck through (23 quotations of 22 rows contain such a word: `method/checks/struck_text_hits.tsv`; the decision on each is in `method/checks/struck_text_decisions.tsv`). 1 added test was withdrawn because the script found its words struck through; 1 added row was withdrawn (kept off the table) because its passage was seen struck through on the page image; the script had flagged no quotation of it (`method/checks/final_corrections.jsonl`).
- **Programs and their parts.** 11 of the 610 activities are programs described as a whole (for example a four-country campaign program); their 45 named parts (for example each country's campaign) are separate activities and are also counted. Without the 11 programs there would be 599.

## Licence
Tables, text, catalogue and figures: CC BY 4.0. Scripts: MIT. Full terms: `LICENSE.md`.
Scripts not included because they are tied to the accounts and paths of the machine they ran on: `build_release.py`, `driver_builder.sh`, `driver_c1.sh`, `driver_c2.sh`, `driver_doubt_chain.sh`, `driver_doubt_pool.sh`, `driver_lane.sh`, `driver_r1_wave.sh`, `driver_x1.sh`, `driver_x2.sh`, `driver_x2b.sh`, `driver_x3.sh`, `pick_home.py`, `record_models.py`, `wait_lanes_snapshot.py`.
