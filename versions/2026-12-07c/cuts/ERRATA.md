# Erratum to amounts.tsv of version 2026-12-07c (written 2026-12-07)

The column `scope` of `amounts.tsv` says whether a printed amount is the cost of "this activity", of a "part" of it, or the budget of a
"larger program or award". It was judged by two readers who saw one passage at a time, so it is relative to what that PASSAGE records.
The table prints it beside a catalogue activity, which is often the whole program: there a program's own budget can carry "larger
program or award" (for example the Media Program in Ukraine's $75 million) and a sub-budget can carry "this activity". Found when a
figure was being drawn from the table.

`amounts.tsv` is left as built. `amounts.v2.tsv` has the same 110 lines and columns, plus `scope_for_the_catalogue_activity`: the scope
relative to the catalogue activity named on the line, judged again for every line by two more independent readers from all rows of the
activity and the pages (105 lines the same from both; 5 decided by the supervisor), with the words of the page that decide it
(`scope_evidence`, its document and page) and a note. Values: `own total` (the budget, award or cost of the activity as a whole),
`own, one of several figures` (of the whole activity but not its total: one funding source, one year's allocation, a figure to date),
`part`, `larger` (the budget of something the activity sits in), `rate` (a recurring cost: per year, per month, per country), `unclear`.

Counts in `amounts.v2.tsv`: own total 72; own, one of several figures 8; part 14; larger 6; rate 9; unclear 1.

| `scope` in amounts.tsv (relative to the passage) | lines | `scope_for_the_catalogue_activity` |
|---|---|---|
| larger program or award | 6 | own total |
| larger program or award | 4 | larger |
| larger program or award | 1 | part |
| part | 7 | part |
| part | 2 | rate |
| this activity | 66 | own total |
| this activity | 7 | own, one of several figures |
| this activity | 7 | rate |
| this activity | 6 | part |
| this activity | 2 | larger |
| unclear | 1 | own, one of several figures |
| unclear | 1 | unclear |

`amounts.v2.tsv` also has `page_of_the_for_words`: `page` is the page of the row's main quotation, and on 18 lines the amount and
the words saying what it is for stand on another page of the same document (the row's second quotation); the new column gives that page.

Still a list, not a total: the same money can stand under two activities (a program and its part; a pair kept apart), and some activities
print two different totals; the notes say where. No sum and no ranking is given.
