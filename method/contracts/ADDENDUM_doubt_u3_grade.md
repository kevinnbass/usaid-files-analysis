
# Grade items (this wave only; release doubt-v1.2g, 2026-12-07)

Some items in `given/items.jsonl` carry `"kind": "grade"` and no `test`. For such an item the only question is whether the row's
`grade` is the grade its page supports for the activity the row records (the four grades above: grade what the document shows,
not what you think happened). You are given the same files for it (`given/pages/<item>.txt`, `given/near/<item>.txt`); read the
page as for any other item. When in doubt the verdict is `grade_right`.
As with the other items, for some grade items the supervisor already knows the right answer.

What to hand in for a grade item (one JSON object in `verdicts.jsonl`, like the others):
| field | content |
|---|---|
| `item` | the item id |
| `verdict` | `grade_right` or `grade_wrong` |
| `right_grade` | for `grade_wrong`: the grade the page supports (one of the four, not the grade the row has). Else `` |
| `evidence` | for `grade_wrong`: the words on the page that show the right grade, copied exactly from `given/pages/<item>.txt`, one continuous span of 20 to 400 characters. Else `` |
| `evidence_page` | for `grade_wrong`: the number of the page the evidence stands on. Else `` |
| `reason` | always: one sentence of at most 40 words |
Leave `fit`, `fit_why`, `grade_right` and `attribution` out for grade items. In `REPORT.md` count them apart from the others.
