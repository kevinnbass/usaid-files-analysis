# Addendum to the consolidating contract: release consolidate-additions-v1 (2026-12-07, wave c3)

Read `COMMON_consolidate_v1.md` and `ADDENDUM_consolidate_v1_1.md` first: their section "What counts as the same activity" and
the two rulings bind you. This addendum changes your task and your hand-in. Where it differs from them, it wins.

## Why this round
The catalogue already groups the rows it had into activities. Since then some rows were added: rows that a later check found to
meet a test, and rows a third reader found on pages the first readers had covered. Each of them must now be placed: either it is
one of the activities already in the catalogue, or it is an activity of its own (alone or together with other new rows).

## What you are given (`given/`)
- `items.jsonl`: the rows to place. Fields as the contract describes rows, except that each has an `item` id (`u-NNNN`) instead of
  a uid, and some have `hint`: what a third reader and its two auditors said about where the row belongs. A hint is a lead to
  check against the words, never proof by itself.
- `activities.jsonl`: activities already in the catalogue that share a document, a country or a counterpart with your items, or
  that a hint names. Each has `activity_id`, `label`, `countries`, `counterparts`, `members` (its rows, each with document, page,
  quotation and the reader's `what`; at most twelve are shown, `more_members` counts the rest).

## What to decide for each item
- `existing` with an `activity_id` from `activities.jsonl`: **only on proof** that the item and that activity's rows are the same
  undertaking: the same named program, campaign, award, tool, council, request or meeting, in the same country and period, as the
  contract defines it. Typical proof: the same printed program or award name; the same campaign in the same country and months;
  the same request about the same page or account. Not proof: the same country alone, the same kind of activity, the same
  counterpart alone, a general statement next to a specific instance, a hint alone.
- `new`: everything else. Group new items with each other into new activities by the same proof; an item that matches nothing
  is a new activity by itself. Write each new activity a label in the catalogue's style: at most fifteen plain words naming the
  activity as the rows do (printed program or campaign name where one exists, place, period); no adjectives of judgment, no
  personal names.
- Where the words make a likeness possible but do not prove it (an item and an activity, or two items, or an item and a new
  group), answer `new` (or keep the two groups apart) and record the pair in `doubtful_pairs.tsv`. A wrong merge hides an activity;
  a missed one can be mended later.
**Some items were put there on purpose by the supervisor, with a known answer** (some are rows of a listed activity whose
membership was hidden from you; some belong to an activity that is not listed). You are not told which or how many. A lane that
answers such an item wrongly is reported by name. Do not hunt for them: judge every item by its words.

## Hand-in (replaces the contract's `activities.jsonl` and `maybe_same.tsv`)
1. `assignments.jsonl`, one JSON object per item:
   | field | content |
   |---|---|
   | `item` | the item id |
   | `answer` | `existing` or `new` |
   | `activity_id` | for `existing`: the activity's id from `activities.jsonl`; else `` |
   | `group` | for `new`: your new activity's id (`g01`, `g02`, ...); else `` |
   | `proof` | for `existing`: at most sixty words on what shows the item is that activity (the shared name, place, period); else `` |
   | `words_item` | for `existing`: a list of one or more exact passages (at least 3 words each) copied from the item's own fields (quote, quote2, what, usaid_unit, counterpart, country, period_printed, amount_printed, award_printed, doc_title) that carry the proof; else `[]` |
   | `words_activity` | for `existing`: a list of one or more exact passages (at least 3 words each) copied from the fields of a member row of that activity that carry the proof; else `[]` |
2. `new_activities.jsonl`, one JSON object per group you formed: `group`, `label`, `members` (item ids, at least one), `basis`
   (for two or more members: at most sixty words on what in the rows' words shows they are one activity; else ``), `shared_words`
   (for two or more members: a list of exact passages, at least 3 words each, each standing in at least two of the group's items;
   else `[]`). Every item answered `new` is in exactly one group.
3. `doubtful_pairs.tsv`, tab-separated with header `a	b	why_unsure`: each side is one of your item ids, one of your group ids or
   an `activity_id` from `activities.jsonl`; at least one side is an item or group. May hold only the header.

## Finishing
1. `python3 -I given/check_consolidate_additions.py` in your folder until it prints `CHECK PASS` (every item answered once, ids
   real, every passage of `words_item`, `words_activity` and `shared_words` found again in the given fields).
2. `REPORT.md`: items given; how many `existing` and `new`; new activities formed and their sizes; doubtful pairs; the answers you
   were least sure of and why; anything in the contract or this addendum that was unclear. Its last line is exactly
   `consolidation: complete` or `consolidation: incomplete <reason>`.
3. `ROUNDS.md`: an entry of at most 30 lines. If it already has an entry you were restarted: keep your files and continue.
Time limit: two hours.
