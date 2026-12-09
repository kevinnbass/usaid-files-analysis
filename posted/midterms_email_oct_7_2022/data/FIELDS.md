# The data behind this scene card (`data/`)

Tables are UTF-8, tab-separated, with a header line, written by Python's `csv` module; read them with a CSV reader. The forms are
those of the Meta cards (`posted/meta_cards/data/FIELDS.md`); what differs is said here.

| file | what it is |
|---|---|
| `story.tsv` | the card's specification, one line: `card`, `form` (`scene`), `kicker`, `headline`, `spec` (JSON: the card's blocks; each block a `scene`, a `label`, a `who` line, its `quotes`, a `grade` and a `limit`). In any text, `{q:<qid>}` is a quotation of `quotes.tsv`, drawn in straight double quotation marks; `{<person_id>}` is a person of `NAMES_HELD.tsv` drawn by name and role, `{<person_id>:name}` by name alone; `{t:<document>}` is the posted title of a file. A quotation may carry `speaker` `other` (a grey bar); an empty `limit` draws none |
| `scenes.tsv` | one line a scene: `scene`, `row` (the row of the data repository, `rows.uid`; empty: words in no row), `document`, `page`, `also_page`, `header_page` and `header_line` (the header line of the message quoted, or the date line of the page, as the page prints it), `date_iso`, `date_of`, `date_words` (as drawn), `message`, `nature`, `split`. A block whose scene has no row draws, in place of a grade, the line `no_grade_line` of `company.json` |
| `quotes.tsv` | every quotation the card draws: `qid`, `scene`, `row` (the row whose words hold the quotation, where one does), `document`, `page`, `page_source` (`text layer`, or OCR of the page image with the words read against the page image), `quote` (word for word) |
| `company.json` | the masthead, foot, key and fixed lines; `allowed_names` (none: every name is in `NAMES_HELD.tsv`); `names_rule`; `not_names` (capitalised words that are not names of persons, for check N2); `done_words` and `content_action_words` (checks P1 and P2); `page_words_outside_rows` (quoted page words in no row, each with its reason); `word_limit_lifted` (quotations drawn whole past 25 words, with their exact counts); `no_grade_line`; `pronoun_rule` |
| `NAMES_HELD.tsv` | the one table of the people the card draws, in the columns of the Meta cards' table: name as the pages print it (`name_on_page`), `print_name`, the role drawn and as printed with its page (`role_a_*`; where the role stands off the scene's page, `role_a_src_form` and `role_a_src_lead` word the line that names that page), `name_at` (the pages that print the name: check N3), `name_role_form`, `pronoun` (`none` for all: the card prints none) |
| `controls.tsv` | the faults `check_figure.py --control` plants, one at a time, besides one altered word in every quotation: `rule` (the rule that must report it), `target`, `kind`, `old`, `new`, `what` |

`../elements.tsv` (`element`, `card`, `kind`, `text`, `claims`) lists every string drawn (kind `no_grade`: the line that says a
block's words are in no row; kind `role_src`: a line naming the file and page that print a title drawn from outside the scene's own
page); `../claims.tsv` one line a claim, in the kinds of the Meta cards: `quote` (Q:), `date` (D:), `grade` (G:), `title` (T:),
`role` (R:), `name` (N:), `scene` (S:), `count` (C:), `fixed` (F:).
