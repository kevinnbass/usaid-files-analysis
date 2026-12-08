# The data behind the Samantha Power cards (`posted/power_cards/data/`)

The tables are UTF-8 and tab-separated, with a header line, written by Python's `csv` module: a cell that holds a tab, a line break
or a double quotation mark stands in double quotation marks (inner marks doubled). Read them with a CSV reader (Python:
`csv.DictReader(f, delimiter='\t')`, file opened with `newline=''`), not line by line: 38 quotations in `rows.tsv` hold line breaks.
These rows carry test marks (`tests`), so they belong to the analysis repository only. Staff names stand in the rows as the
released e-mails print them; the cards themselves name other staff by role.

| file | lines | what it is |
|---|---|---|
| `rows_checked.jsonl` | 365 | the rows the cards rest on: one JSON object per line |
| `rows.tsv` | 365 | the same rows, the same columns in the same order |
| `rows_not_used.tsv` | 36 | rows of the readings left out, with the reason |
| `episodes.tsv` | 365 | the judged episode and role of every row |
| `episodes_adjudication.tsv` | 4 | what the supervisor changed in the proposed episode table |
| `date_settlements.tsv` | 2 | dates settled by hand |
| `passages_report.tsv` | 15 | how rows of different files or pages form one passage |
| `story.tsv` | 10 | the cards' specification, one line per card, as the posted build power-v10 read it (`../corrected/story.tsv`: the same columns, card 10's second line of `read_lines` corrected) |
| `person.json` | | the person file: her name, office, the names the cards may print, the limits, the fixed words |
| `OFFICE_DATES.md` | | the saved record of her dates of office (byte for byte the project's record) |
| `saved/` | | the five saved files `OFFICE_DATES.md` names: the two captures of her page and the three lists of the Internet Archive's index, byte for byte as the project keeps them (sha256 in `../PACK.tsv`); the saved copy of congress.gov's tables it cites is the author's record, not in the repositories |

(Lines are records, without the header.)

## How the rows were made
A search of the text of all 459 posted files for her name and her office listed the pages it hit
(`../build/inputs/INVENTORY_pages.tsv`: 281 pages in 122 files; `class` `named` on the 74 pages that carry her name). Two readings,
working apart, read the pages about her and wrote down rows (reader ids `p1_…` and `p1b_…`); 310 of the 365 rows below stand on
pages of that list, and 97 of their 98 files are files of that list. Every row a reader wrote down was judged by two auditors
working apart (`p2_…` and `p2b_…`). By the author's record, the readers and auditors were AI models (which model ran each is also the author's record; `method/models.tsv` lists the models of the catalogue's waves, not these). The two readings' rows were put into one list of 401
joined rows (`../build/inputs/person_rows_joined.frozen.jsonl`: 294 hold a row of each reading, 55 of the first only, 52 of the
second only; the auditors' answers are in `../build/inputs/RESULTS_rows.tsv`). `../build/make_person_rows_checked.py` keeps a
joined row only when both auditors found its quotation on the page and both judged it to be about her, every opinion (readers and
auditors) names the same kind, `how_shown` is the same in every opinion and fits the kind; it keeps a test only when both auditors
call it shown. The other 36 joined rows go to `rows_not_used.tsv`.

## `rows_checked.jsonl` and `rows.tsv`
| field | content |
|---|---|
| `row_id` | `P-` and the number of the joined row it was kept from (`j-<n>` of `../build/inputs/person_rows_joined.frozen.jsonl`): 365 ids from `P-0001` to `P-0401`, with gaps where a joined row was not kept |
| `doc_id` | the file's id in the data repository (`documents.tsv`, `text/<doc_id>.txt`) |
| `page` | the page, as `text/<doc_id>.txt` marks it (`===== page N [...] =====`); a whole number |
| `quote` | the quotation, word for word from that page |
| `kind` | `said` (words a document attributes to her, 30 rows), `did` (something a document reports she did, 32), `asked_of_her` (a request made of her: an invitation, a meeting request, a request for her decision, 33), `prepared_for_her` (a briefer, talking points, remarks or a memo written for her, 94), `planned_for_her` (something scheduled, proposed or planned for her, 85), `said_of_her` (what others say of her, 91) |
| `what` | the readers' account of what the passage shows, in one sentence |
| `how_shown` | `done` (reported as having happened), `planned`, `prepared` (written for her; no showing she used it), `asked` (asked of her; no showing of her answer) |
| `date_printed` | the date as the document prints it; empty when the row is used without a date (26 rows) |
| `date_where` | the line of the document in which that date stands |
| `date_iso` | the same date as YYYY-MM-DD; empty on 25 rows |
| `counterparts` | the outside parties and persons the row concerns, as the page names them (a list; in `rows.tsv` joined by `; `) |
| `topic` | a few words on the subject |
| `tests` | the tests (`T1` … `T6`, named in the analysis repository's `TESTS.md`) that both auditors call shown (a list; in `rows.tsv` joined by a space) |
| `status_words` | words of status on the page, such as `PREDECISIONAL` or `Draft`; mostly empty |
| `episode`, `episode_label`, `role` | from `episodes.tsv` (below) |
| `speaker` | `Samantha Power, as the document records her words` on the 30 rows of kind `said`; `the document` on all others |
| `doc_title`, `doc_address` | the file's posted title and address (`title_on_usaid_gov`, `address_on_usaid_gov` of the data repository's `documents.tsv`; equal on all 365 rows) |
| `named_on_page` | `yes` when the page carries her name (207 rows), `no` (158) |
| `why_her` | where the page does not carry her name, the words that make the passage about her (such as `INFORMATION MEMO FOR ADMINISTRATOR POWER`); empty exactly where `named_on_page` is `yes` |
| `attributed_by` | on the 30 rows of kind `said`, the words of the document that give the quotation to her; empty on all others |
| `readers` | the reading rows behind the row (`p1_<lane>-r-<n>` first reading, `p1b_<lane>-r-<n>` second reading) |
| `auditors` | the audit answers behind it: lane and question, for each of the two auditors (`p2_<lane> q-<n> p2b_<lane> q-<n>`) |
| `passage` | the passage the row belongs to (`Q-0001` …; rule A below); 325 passages |
| `passage_rows` | the number of rows in that passage |
| `passage_files` | the files of that passage (a list of doc ids, sorted; in `rows.tsv` joined by a space) |
| `passage_kind` | the first kind among the passage's rows in the order said, did, asked_of_her, planned_for_her, prepared_for_her, said_of_her |

The 365 rows come from 98 files and form 325 passages and 67 episodes.

## Rule A: what a passage is
A passage is one stretch of quoted words: the same words in two rows or two files count once. Two rows are one passage when, after
folding (Unicode NFKC; zero-width characters and soft hyphens dropped; curly quotation marks and long dashes straightened; white space
collapsed; case folded):
- (i) they name the same file and page, and the quotations are equal, or one contains the other with the shorter at least 25
  characters; or
- (ii) they name another file or page, and the quotations are equal and at least 40 characters long, or one contains the other with
  the shorter at least 40 characters; and it is not the case that both rows carry a `date_iso` and the two differ.

Links are followed through (a row linked to one row of a passage joins it); nothing else is merged. The one implementation is
`passage_groups` in `../build/build_person_cards.py`.
The change of 2026-12-08: until then clause (ii) joined rows of different files or pages only when their quotations were equal. The
second audit (finding `power-v9-F033`, `../checks/`) showed one sentence standing in two files, quoted whole by one reader and in
part by the other, counted as two passages although the cards say the same words in two files count once. Since then clause (ii)
also joins them when one quotation lies wholly inside the other, the shorter at least 40 characters, and their dates do not differ.
The 365 rows form 325 passages under the rule as it stands, and 338 under the rule before the change (both recounted with
`passage_groups`, the second with the added branch switched off).

## `rows_not_used.tsv`
`jid` (the joined row, as in `../build/inputs/person_rows_joined.frozen.jsonl`), `doc_id`, `page`, `why_not_used`, `quote_start`
(the first 200 characters of the quotation). `why_not_used` names each opinion: `about her: p2 <answer>, p2b <answer>` (an auditor
did not judge it to be about her: `no` or `not_established`), `kind differs: <kinds>`, `how_shown differs: <values>`, joined by `; `
where several apply. Of the 36: 9 begin with `about her`, 22 with `kind differs`, 5 with `how_shown differs`.

## `episodes.tsv` and `episodes_adjudication.tsv`
`episodes.tsv`: `row_id`, `episode` (its id; rows sharing an episode are one event or dealing), `episode_label`, `role`. Every used
row has one line. The roles: `held` (the page reports the meeting, call or exchange as having taken place; 84 rows), `asked` (35),
`arranged` (31), `planned` (54), `prepared` (96), `follow_up` (26), `declined` (3), `mention` (36). A card says "held", "met" or
"took place" only of rows of role `held`.
`episodes_adjudication.tsv`: `row_id` (empty where the change is to an episode as a whole), `episode`, `field` (`role` or
`episode_label`), `proposed`, `decided`, `why`, `decided_utc`. Its four lines are the supervisor's changes to the proposed table:
rows P-0386, P-0387 and P-0388 (a press readout that says "Today, Administrator Power met", drafted the day before the meeting) from
`held` to `prepared`, and that episode's label.

## `date_settlements.tsv`
`row_id`, `date_iso`, `date_printed`, `date_where`, `why`: a row's date replaced by hand, with the reason, before the passages are
formed.

## `passages_report.tsv`
`line` (`group`: a passage formed with clause (ii); `near_miss`: two rows, one quotation inside the other, that stand in two
passages because the contained one is too short or the dates differ; `stop`: rows of one passage with dates on different days, which
stop the row maker), `passage`, `rule` (`ii`, or `i+ii` where clause (i) also joined rows on one page; `not merged` on a
`near_miss`), `rows`, `files_pages` (`doc_id:page` of each row), `kinds`, `dates` (`-` for none), `chars` (the length of the
shortest folded quotation), `reason`, `quote_start` (the first 160 characters). The file holds 15 lines, all `group`: there is no
near miss and no stop.

## `story.tsv`
`card` (1-10), `kind` (`lead`, `quote`, `who`, `sources`), `headline` (as printed; numbers recounted from the rows), `point` (the
card's point in one sentence; not printed), `follows` (why the card stands where it does; not printed), `proving_rows` (the rows or
episodes it rests on), `spec` (JSON): for `lead`, the lead number and its rule (`number`), the words beside it (`unit`), the line
under it (`sub`, with `{p}`-style places filled from `sub_counts`), the bullets and the rules of the numbers in the headline
(`headline_counts`); for `quote`, the rows quoted, in order (`quotes`: `row`, and where a quotation is cut, the piece); for `who`,
the episodes listed and their labels (`episodes`), the columns (`columns`) and the rule of the headline's numbers; for `sources`,
the lines on what was read (`read_lines`, places filled by the builder), the line on who checked (`checked`) and the documents
listed (`documents`: `quoted` = every file quoted on the cards).
A count rule is `{"of": ..., "where": {...}}`: `of` `row_id` counts rows, `passage` passages, `episode` events (a row with no
episode is its own), `doc_id` files, `page` pages; `where` keeps the rows whose field is one of the values listed (`tests`: any of
them). `../claims.tsv` gives every printed number with its rule.

## `person.json`
`person`, `name`, `slug`; `role_line` and `office` (the line under her name: `office.label`, with `office.source` pointing to
`OFFICE_DATES.md`); `term` (the term given to the readers, with its source as the project recorded it); `name_forms`, `role_forms`,
`lead_forms`, `power_token`, `stop_phrases`, `lead_stop`, `drafted_words`, `note`, `made_up_control` (the search for the pages that
name her or her office, and its control with a made-up name); `allowed_names`, `allowed_names_basis`, `names_rule`, `not_names`,
`counterpart_aliases` (who besides her may be named on a card, and why); `masthead`, `foot` (fixed words of every card); `limits`
(which of the builder's limit sentences card 10 prints); `drafted_note`. Values are as the project wrote them, including its notes
to itself; `term.source` and `office.source` were reworded on 2026-12-08, after power-v10 was built, to name no local tool (no card
prints either; `office.source` stands in the `how` of `1:office` in the `record.tsv` the builder writes).

## `OFFICE_DATES.md`
The saved record behind "confirmed by the Senate April 28, 2021": the Senate's vote on her nomination and the saved copy of her
official page, as the project recorded them.
