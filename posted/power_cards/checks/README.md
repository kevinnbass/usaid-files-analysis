# The checks of the Samantha Power cards

Before the cards were posted, three builds of them were audited in turn: power-v8, power-v9 and power-v10. Power-v8 and power-v9
were corrected after their audits and are not published as pictures; the ten pictures of this pack are power-v10. Each audit gave
the card set to three lanes working apart, each lane one AI model with its own folder: two clean lanes (`pc1_01` and `pc1b_01` for
power-v8, `pc2_01` and `pc2b_01` for power-v9, `pc3_01` and `pc3b_01` for power-v10) and one control lane (`pc1ctl_01`, `pc2ctl_01`,
`pc3ctl_01`). The lane folders (the lanes' cards, verdicts, recounts and reports) stay outside the repositories; what they found is
here.
The pack's builder found one more inexact sentence after the third audit and after the author had posted the cards: card 10's
`c10.read_line02` says the set uses "the 325 passages both auditors confirmed as on the page and about her", where both auditors confirmed
336 and the set uses the 325 that every reader and auditor also classed the same way (`cardcheck_findings.pack.tsv`, disposition
`power-v10-pack-1`). The posted card stays in this pack as posted, and the corrected card 10 stands in `../corrected/` (build power-v12).

## What a lane was given and asked
By the author's record (the lanes' brief and what they handed in stay in their folders, outside the repositories), a lane was told that the cards had been built from a table of rows, each row one thing one posted document shows about her, with an
exact quotation and page, and that it was the check by someone who did not build them. It was told that the supervisor might have
altered elements on purpose (a number, a label, a date, a word of a headline), not whether, which or how many, and that the cards'
own tables are claims, not sources. Its main task: a card must never let a reader take words drafted for her, a plan or a request
made of her for something she said or did, and may say "took place", "held" or "met" only where rows of role `held` and their pages
show it. By the same record, it was given the cards (PNG, and tall cards cut into pieces), every string on them with the rows it is said to rest on,
every number with the filter the builder says produced it, the rows (`rows_checked.jsonl`), rule A (what a passage is) as a script,
the posted titles and the full text of each file behind the rows, the list of pages of all 459 files that carry her name or her office and the saved record of her dates of office (these two only in the third audit, of power-v10: the packs of power-v8 and power-v9 held neither, and of the files only the 98 with a row; `cardcheck_dispositions.tsv`, power-v8-F001 and -F019, power-v9-F001 and -F002), and the six tests as the readers' contract defines them.
It handed in: a recount of every number, made by a script of its own; one verdict per element (`ok`; `wrong`, a file it was given
contradicts it; `unsupported`, nothing it was given supports it; `overstates`, it says more than its rows and pages, such as a plan,
a draft or a request read as an act; `cannot_check`), with `act_reading` (`yes` when a reader who sees only the card would take a
plan, a draft or a request for something she said or did; `no`; `na`); and other findings on the cards as a whole (text cut off,
a person other than her named, a motive asserted, a share of the agency's work implied, anything that would mislead).

## What a planted fault is
The control lane was given the same brief and the same files, except that its copy of the cards was built with six elements false
on purpose; the clean lanes' copies carry the true text. A planted fault says nothing about the documents: it exists only in the
control lane's copy. When this pack was made, its builder read the nine lane folders (the author's record: they are not in the repositories): in each audit the control lane's list of elements
carries the planted text of all six and the clean lanes' lists the true text, and no file there carries the key
(`personcard_plants_<build>.jsonl`), by its name or its fields. In each audit the six were: a
changed number (card 1, the lead number: 6 for 3), a quotation's label and note changed so that words prepared for her read as her
own (card 5), a moved date (card 4 in power-v8 and power-v9, card 5 in power-v10), a headline given an act it does not show (card 2:
"; she agreed" added), and a bullet's number counted in rows where the card says passages (card 1). A plant is caught when the
control lane gives its element a verdict other than `ok`, or `act_reading` `yes`.

## The files
| file | lines | what it is |
|---|---|---|
| `cardcheck_findings.power-v8.tsv`, `.power-v9.tsv`, `.power-v10.tsv` | 50, 38, 24 | every verdict other than `ok`, every `act_reading` `yes`, and every other finding of the three lanes, one line each (`finding_id`, `lane`, `element`, `card`, `kind`, `planted` = `yes` on a planted element, `verdict`, `act_reading`, `text` = the element's text in that lane's copy, `why`, `should_be`); `kind` `other` = an other finding, whose `element` says where |
| `cardcheck_findings.pack.tsv` | 1 | the finding of the pack's builder after the third audit, in the same columns (`lane` names the builder) |
| `cardcheck_dispositions.tsv` | 95 | the supervisor's answer to every finding not on a planted element: `finding_id`, `disposition` (`no change`, `corrected in power-v9`, `corrected in power-v10`, `corrected in power-v11`: power-v11 and power-v12 draw the same corrected card 10), `why`, `by` (who and when, UTC) |
| `personcard_plants_power-v8.jsonl`, `-v9.jsonl`, `-v10.jsonl` | 6 each | the key: `lane`, `element`, `card`, `kind`, `plant`, `planted` (the false text), `true` (the card's text), `caught_by_build_checks` (which of the builder's own checks failed on the planted element when the control's cards were built), `caught_by` |
| `personcard_score_power-v8.tsv`, `-v9.tsv`, `-v10.tsv` | 3 each | the scorer's line per lane: `elements`, `planted`, `caught`, `missed`, `recount_differs` (numbers on which the lane's recount and the build's record differ) |
| `recount_checks.py` | | recounts the above from these files alone |

The line counts are without the header. By the author's record, these files, unchanged, are the project's `data/rows/power/cardcheck_findings.<build>.tsv`,
`data/rows/power/cardcheck_dispositions.tsv` and the six score and key files of `data/keys/`; `cardcheck_findings.pack.tsv` was written
by the project's `scripts/make_power_cards_pack.py` from the pack builder's report, its numbers recounted by script.

## The counts, recounted
`python3 -I -B checks/recount_checks.py` (from the pack's folder; Python 3 only) prints:

```
power-v8: 50 findings from 3 lanes
  pc1_01: 259 elements; verdicts ok 256, unsupported 1, wrong 2; act_reading yes 0; other findings 12; recount_differs 0 (score file)
  pc1b_01: 259 elements; verdicts ok 255, cannot_check 1, unsupported 1, wrong 2; act_reading yes 0; other findings 12; recount_differs 2 (score file)
  pc1ctl_01: 259 elements; verdicts ok 249, cannot_check 1, overstates 3, unsupported 1, wrong 5; act_reading yes 5; other findings 9; planted 6: caught 6, missed 0; recount_differs 3 (score file)
  findings 50: on planted elements 6; with a disposition line 44 (corrected in power-v9 26, no change 18); without one, planted ones excepted, 0
power-v9: 38 findings from 3 lanes
  pc2_01: 258 elements; verdicts ok 256, cannot_check 1, unsupported 1; act_reading yes 0; other findings 8; recount_differs 2 (score file)
  pc2b_01: 258 elements; verdicts ok 255, cannot_check 1, overstates 1, unsupported 1; act_reading yes 1; other findings 8; recount_differs 3 (score file)
  pc2ctl_01: 258 elements; verdicts ok 250, cannot_check 1, overstates 3, unsupported 1, wrong 3; act_reading yes 4; other findings 9; planted 6: caught 6, missed 0; recount_differs 2 (score file)
  findings 38: on planted elements 6; with a disposition line 32 (corrected in power-v10 9, no change 23); without one, planted ones excepted, 0
power-v10: 24 findings from 3 lanes
  pc3_01: 259 elements; verdicts ok 259; act_reading yes 0; other findings 6; recount_differs 0 (score file)
  pc3b_01: 259 elements; verdicts ok 259; act_reading yes 0; other findings 5; recount_differs 0 (score file)
  pc3ctl_01: 259 elements; verdicts ok 253, overstates 3, wrong 3; act_reading yes 3; other findings 7; planted 6: caught 6, missed 0; recount_differs 0 (score file)
  findings 24: on planted elements 6; with a disposition line 18 (no change 18); without one, planted ones excepted, 0
found after the audits: 1 finding (figpack_p (the pack's builder)); with a disposition line 1 (corrected in power-v11 1)
disposition lines 95; for no finding in these files: 0
RECOUNT AGREES
```

`ok` is the elements given less the findings with another verdict. `recount_differs` is copied from the score file: the lanes'
`recount.tsv` files stay in their folders, so it cannot be recounted here. The script also checks that the scorer's planted, caught
and missed agree with the key and the findings, and that the findings marked `planted` are exactly the key's elements.

A disposition `no change` says why the card stands as it is (for example, that a lane lacked a file the next pack then carried); a
disposition `corrected in power-vN` says what the next build changed. A later reader can match every power-v10 string against
`../elements.tsv` and recheck it with `../check_figure.py`.
