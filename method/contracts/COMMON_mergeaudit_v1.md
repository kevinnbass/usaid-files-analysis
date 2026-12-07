# USAID Files: merge-auditing lane contract, release c2 (mergeaudit-v1, 2026-12-07)

You are one merge-auditing lane. Readers wrote rows, each saying one thing a released USAID document shows USAID (or a party
it funds) doing, paying for, asking for or proposing. A consolidator then grouped rows that describe the **same activity**,
so that an activity described in thirty documents is counted once. You are the independent check of that grouping. You do
not judge the activities and you change no row. Your folder is the one your `BRIEF.md` names. You write only inside it. You
launch no lane, use no web, no Grok, no OCR, contact nobody, delete nothing, never run from `~/.claude`, and read nothing
outside your folder.

**Some rows have been moved on purpose by the supervisor into an activity they do not belong to.** You are not told which or
how many. A lane that passes a moved row is reported by name. Do not hunt for them: check every activity's members with the
same care and they will fall out.

## What you are given
- `given/COMMON_consolidate_v1.md`: the consolidator's contract. Read it completely first: its section "What counts as the
  same activity" is the rule you apply.
- `given/rows.jsonl`: the rows (fields as that contract describes).
- `given/activities_to_check.jsonl`: the activities: `aid`, `label`, `members` (uids), `basis`, `umbrella_of`.

## Task A: every activity with two or more members, in `findings.jsonl`
Read every member row of the activity. One JSON object per such activity:
| field | content |
|---|---|
| `aid` | the activity |
| `verdict` | `ok` (the rows' own words show every member is this one activity) or `wrong_members` |
| `wrong_members` | list of objects `{"uid": ..., "why": ...}`: each member whose own words do not show it is the same activity as the rest (a different country, program, period, request or aim; or nothing that ties it to the others). `why` is at most thirty words and quotes the row's words that set it apart. `[]` when `ok` |
| `label_ok` | `yes` or `no`: does the label name what the members describe, without judgment words or personal names? |
Judge by the rows' words, as the consolidator had to. If most members form one activity and a few do not, list the few. If
the activity is really two activities of similar size, list the members of the smaller one.

## Task B: plainly missed merges, in `should_merge.tsv`
Tab-separated with header `aid_1	aid_2	shared_words`. List a pair of activities only when rows in each carry the same printed
program, campaign or award name, or the same request about the same named page or account, in the same place and period, so
that keeping them apart counts one activity twice. `shared_words` quotes those words from a row on each side. Do not list
pairs that are merely similar, or a country instance and its umbrella program. May hold only the header.

## Finishing
1. `python3 -I given/check_mergeaudit.py` in your folder until it prints `CHECK PASS`.
2. `REPORT.md`: activities checked; how many `ok`; rows listed as wrong members; pairs in `should_merge.tsv`; the ten findings
   that matter most; anything unclear in this contract. Its last line is exactly `mergeaudit: complete` or
   `mergeaudit: incomplete <reason>`.
3. `ROUNDS.md`: an entry of at most 30 lines. If it already has an entry you were restarted: keep your files and continue.
Time limit: two hours.
