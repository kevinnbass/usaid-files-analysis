# Addendum to the merge-auditing contract: release mergeaudit-additions-v1 (2026-12-07, wave c4)

Read `COMMON_mergeaudit_v1.md` first (and the consolidator's contract and ruling it points to). This addendum says what is
different in this round. Where it differs from the contract, it wins.

## Why this round
Rows were added to the catalogue after its activities were built and audited. A consolidator has placed each added row: into an
activity that already existed, or into a new activity (alone or with other added rows). You are the independent check of that
placing.

## What is different in what you are given
`given/activities_to_check.jsonl` has, besides `aid`, `label`, `members`, `basis` and `umbrella_of`, the field `added_members`:
the members placed in this round. In an activity that existed before, the other members were grouped and audited earlier; in a
new activity every member is added. `given/rows.jsonl` holds every member row of these activities.
**Some added members were moved there on purpose by the supervisor** (rows of other activities). You are not told which or how
many. A lane that passes a moved row is reported by name. Check every added member with the same care.

## Task A, changed
For every activity with two or more members, decide for each **added** member whether the rows' own words show it is the same
activity as the rest (the contract's rule, "What counts as the same activity"). List in `wrong_members` only added members; do not
list a member that is not in `added_members`. In a new activity whose members split into two activities of similar size, list
the members of the smaller one. `why` quotes, inside double quotation marks, at least one passage (three words or more) of that
member's row that sets it apart; every passage you put in double quotation marks must stand in that row.

## Task B, unchanged except for the quoting
In `should_merge.tsv`, `shared_words` quotes inside double quotation marks the shared words from a row on each side; every
passage you put in double quotation marks must stand in a member row of one of the two activities.

## Finishing
1. `python3 -I given/check_mergeaudit_additions.py` in your folder until it prints `CHECK PASS`.
2. `REPORT.md` as the contract asks, and ROUNDS.md. Its last line is exactly `mergeaudit: complete` or
   `mergeaudit: incomplete <reason>`.
