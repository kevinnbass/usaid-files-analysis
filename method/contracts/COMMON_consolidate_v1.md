# USAID Files: consolidating lane contract, release c1 (consolidate-v1, 2026-12-07)

You are one consolidating lane. Readers have gone through 459 released USAID documents and written rows, each saying one
thing a document shows USAID (or a party it funds) doing, paying for, asking for or proposing, with an exact quotation. Every
row you are given was checked by a second reader, and where they disagreed by a third. The same activity often appears in
many documents: one advertising campaign may be described in thirty emails, memos and slide decks. Your job is to say which
rows are about the **same activity**, so that activities can be counted once. You do not judge the activities and you change
no row. Your folder is the one your `BRIEF.md` names. You write only inside it. You launch no lane, use no web, no Grok, no
OCR, contact nobody, delete nothing, never run from `~/.claude`, and read nothing outside your folder.

## What you are given
`given/rows.jsonl`: your rows. Fields: `uid`, `doc_id`, `doc_title` and `doc_type` (as usaid.gov lists the document), `page`,
`what` (the reader's one-sentence statement), `quote` (exact words from the document), `usaid_unit`, `counterpart`, `country`,
`activity` (a code for the kind of activity), `grade` (how firmly the document shows it: `A_funded`, `B_done`, `C_proposed`,
`D_discussed`), `tests`, `amount_printed`, `award_printed`, `period_printed`.

## What counts as the same activity
Two rows are the same activity when their own words show the same undertaking: the same named program, campaign, award,
tool, council, request or meeting, in the same place, in the same period. Typical proof: the same printed program or award
name; the same campaign in the same country and months; the same request about the same page or account; the same
reported figures; one row plainly describing a later stage of what another row proposes (the plan for the Kenya pilot and
the report on the Kenya pilot are one activity).
Not the same activity:
- the same kind of thing in different countries (an ad campaign in Serbia and one in Nepal are two activities, even under one
  umbrella program; the umbrella program itself, when rows describe it as a whole, is a third);
- a general statement and a specific instance ("USAID engages platforms" is not the same activity as one request about one
  Facebook page);
- two phases that the rows present as separate efforts with different aims, partners or dates;
- anything where you would have to guess. **When the rows' words do not settle it, keep the rows apart** and record the pair
  in `maybe_same.tsv`. A wrong merge hides an activity; a missed merge can be mended later.
A row that matches no other row is an activity by itself.

## Hand-in
`activities.jsonl`, one JSON object per activity:
| field | content |
|---|---|
| `aid` | your own running id: `a001`, `a002`, ... |
| `label` | at most fifteen plain words naming the activity as the rows do (printed program or campaign name where one exists, place, period). No adjectives of judgment, no personal names |
| `members` | list of the `uid`s that are this activity (at least one) |
| `basis` | for an activity with two or more members: at most sixty words on what in the rows' own words shows they are one activity (the shared name, place, dates or figures), quoting the shared words. `` for a single-member activity |
| `umbrella_of` | list of `aid`s of activities that are country instances or parts of this one, when the rows say so; else `[]` |
Every `uid` in `given/rows.jsonl` must appear in exactly one activity.

`maybe_same.tsv`, tab-separated with header `aid_1	aid_2	why_unsure`: pairs of your activities that may be one activity but
whose rows do not prove it. May hold only the header.

## Finishing
1. `python3 -I given/check_consolidate.py` in your folder until it prints `CHECK PASS` (every uid in exactly one activity,
   fields well formed, `basis` present where needed, `umbrella_of` and `maybe_same.tsv` naming real ids).
2. `REPORT.md`: rows given; activities formed; how many have one member, two to five, more than five; the ten largest
   activities with their labels and sizes; the merges you were least sure of and why; anything in this contract that was
   unclear. Its last line is exactly `consolidation: complete` or `consolidation: incomplete <reason>`.
3. `ROUNDS.md`: an entry of at most 30 lines. If it already has an entry you were restarted: keep your files and continue.
Time limit: two hours.
